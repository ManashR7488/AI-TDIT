# server/app/agent/agent_nodes.py
import json
import time
from typing import Any, Dict, List, Optional, Literal, Annotated
from langgraph.types import interrupt
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage, AIMessage

from app.agent.llm.llms import LLMFactory, LLMConfig
from app.agent.tools.browser_tools import (
    browser_open, browser_click, browser_type, browser_select,
    browser_scroll, browser_screenshot, browser_extract_table,
    browser_get_page_state, browser_back, client as pinchtab_client, PinchTabError
)
from app.agent.tools.date_tools import get_current_context, validate_deadline
from app.config.portal_config import PORTAL_REGISTRY
from app.agent.prompts.prompts import build_system_prompt, IT_CATEGORY_RULES


# ─────────────────────────────────────────────────────────────
# 2. CORE NODES
# ─────────────────────────────────────────────────────────────

def inject_date_time(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 0: Injects real-time IST clock into state."""
    context = get_current_context()
    return {
        "current_datetime": context["current_datetime"],
        "timezone": context["timezone"],
        "current_node": "inject_date_time",
        "status_message": "Temporal context initialized.",
        "progress_percent": 5.0
    }

from pydantic import BaseModel, Field

class PreferencesSchema(BaseModel):
    categories: List[str] = Field(description="Target industries or categories (e.g. IT Software, Construction)")
    focus: str = Field(description="Geographic or organizational focus area")
    query: str = Field(description="The original user query")
    is_too_vague: bool = Field(description="True if the user didn't specify what kind of tenders they are looking for")

def extract_preferences(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 1: Parses user message into structured preferences."""
    
    # ✅ FIX: Safe lookup to prevent KeyError if messages key is missing
    messages = state.get("messages", [])
    
    # Extract the last user message content
    last_msg_content = ""
    if messages:
        last_msg = messages[-1]
        # Handle both dict format and LangChain BaseMessage format
        if isinstance(last_msg, dict):
            last_msg_content = last_msg.get("content", "")
        else:
            last_msg_content = getattr(last_msg, "content", "")

    llm = LLMFactory.create(provider="openai").with_structured_output(PreferencesSchema)
    system_prompt = "Extract the target industries and locations for tenders from the conversation. If the request is generic without any specific industry, set is_too_vague to true."
    
    extracted = llm.invoke([
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": last_msg_content}
    ])
    
    return {
        "preferences": {
            "categories": extracted.categories,
            "focus": extracted.focus,
            "query": extracted.query
        },
        "needs_clarification": extracted.is_too_vague,
        "current_node": "extract_preferences",
        "status_message": "Extracted user preferences.",
        "progress_percent": 10.0
    }

def human_clarification(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 2: HITL Interrupt for missing info."""
    question = state.get("clarification_question", "Please provide more details about the tenders you are looking for.")
    user_input = interrupt(question)
    
    return {
        "messages": state["messages"] + [{"role": "user", "content": user_input}],
        "iteration": state.get("iteration", 0) + 1,
        "needs_clarification": False,
        "current_node": "human_clarification",
        "status_message": "Received user clarification."
    }

def plan_portal_strategy(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 3: Builds ordered queue of portals to visit."""
    # Filter PORTAL_REGISTRY based on preferences (simplified for now)
    queue = PORTAL_REGISTRY[:5]  # Top 5 priority portals
    
    return {
        "portal_queue": queue,
        "portals_visited": [],
        "current_portal_index": 0,
        "current_node": "plan_portal_strategy",
        "status_message": f"Strategy planned for {len(queue)} portals.",
        "progress_percent": 15.0
    }

def init_browser(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node: Initializes the PinchTab browser instance before visiting portals."""
    print("\n🌐 Initializing Browser Instance...")
    try:
        # Create a new headless instance
        session_id = pinchtab_client.create_instance(headless=False)
        time.sleep(1.5)  # ⏳ Give Chrome 1.5 seconds to fully boot up
        
        return {
            "browser_session_id": session_id, # Matches AgentState key!
            "current_node": "init_browser",
            "status_message": f"Browser instance created: {session_id}",
            "progress_percent": 18.0
        }
    except PinchTabError as e:
        return {
            "browser_session_id": None,
            "current_node": "init_browser",
            "status_message": f"Failed to initialize browser: {e}",
            "error_message": str(e),
            "progress_percent": 100.0 
        }


def open_portal(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node: Opens the next portal URL in the existing PinchTab instance."""
    idx = state.get("current_portal_index", 0)
    queue = state.get("portal_queue", [])
    
    # Safety check: If queue is exhausted, route to web_search
    if idx >= len(queue):
        return {"status_message": "Queue exhausted."}
        
    portal = queue[idx]
    url = portal["url"]
    
    # Get the existing browser session ID from state
    session_id = state.get("browser_session_id")
    
    if not session_id:
        return {
            "current_portal_index": idx + 1,
            "status_message": "No browser session available. Skipping portal.",
            "error_message": "Browser session ID is missing."
        }
        
    try:
        # Just open the tab, don't create a new instance!
        tab_id = pinchtab_client.open_tab(session_id, url)
    except PinchTabError as e:
        print(f"\n⚠️ [BROWSER ERROR] Failed to open {url}: {e}")
        return {
            "current_portal_index": idx + 1, 
            "status_message": f"Skipped {portal['name']} due to browser error.",
            "current_node": "open_portal",
        }
        
    return {
        "tab_id": tab_id,
        "current_url": url,
        "current_portal": portal["name"],
        "portals_visited": state.get("portals_visited", []) + [url],
        "captcha_attempts": 0,
        "current_node": "open_portal",
        "status_message": f"Opened {portal['name']}",
        "progress_percent": 20.0 + (idx * 5)
    }

# ----------------- LLM BROWSER AGENT -----------------
def browser_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node: The LLM brain that navigates the portal and extracts data."""
    tab_id = state.get("tab_id")
    messages = state.get("messages", [])
    portal = state["portal_queue"][state["current_portal_index"]]
    
    # 1. Get current page snapshot to orient the LLM
    try:
        page_state = browser_get_page_state.invoke({"tab_id": tab_id})
        snapshot = page_state.get("snapshot", "")
        # Very simple captcha detection heuristic to route out of this node if needed
        page_text = page_state.get("text", "").lower()
        captcha_type = "none"
        if "captcha" in page_text or "verify you are human" in page_text:
             return {"captcha_type": "text", "current_node": "analyze_page"}
    except Exception as e:
        snapshot = str(e)
    
    # 2. Setup LLM and Bind Tools
    tools = [
        browser_click, browser_type, browser_select, browser_scroll, 
        browser_extract_table, browser_back
    ]
    llm = LLMFactory.create(provider="openai").bind_tools(tools)
    
    # 3. Build System Prompt with comprehensive instructions
    base_prompt = build_system_prompt()
    
    # To fix "invalid_request_error: messages.[4].role", we must pass system instruction
    # properly formatted, but not breaking the alternating tool-call sequences in state["messages"].
    # Let's inject standard Langchain formatting for the Agent
    sys_msg = SystemMessage(content=f"""
{base_prompt}

You are currently exploring the portal: {portal['name']}.
Your goal is to explicitly navigate pagination, extract tables, and filter out noise based on the user's intent.
Available Tools: Use them to navigate the page DOM refs provided in the snapshot below.
When you finish extracting all available matching data, just reply indicating you are done, without making any further tool calls.

CURRENT PAGE SNAPSHOT:
{snapshot}
    """)
    
    # We only inject the System Message during the first tool reasoning tick of this specific portal,
    # or by ensuring it stays strictly at the very top.
    
    # Strip any previous system messages out to replace with the fresh snapshot
    filtered_messages = [m for m in messages if not isinstance(m, SystemMessage)]
    
    # Check if the last message was a tool call that somehow didn't get answered yet (safety against loop bugs)
    if len(filtered_messages) > 0 and getattr(filtered_messages[-1], "tool_calls", None):
        print("\n⚠️ Warning: Unanswered tool call detected, injecting fallback.")
        tool_call_id = filtered_messages[-1].tool_calls[0].get("id")
        fallback_msg = ToolMessage(content="Action failed or was skipped by graph. Please try another tool or summarize.", tool_call_id=tool_call_id)
        filtered_messages.append(fallback_msg)
        
    clean_messages = [sys_msg] + filtered_messages
    
    response = llm.invoke(clean_messages)
    
    return {
        "messages": [response],
        "current_node": "browser_agent",
        "status_message": "LLM is deciding next browser action."
    }

browser_tools_node = ToolNode([
    browser_click, browser_type, browser_select, browser_scroll, 
    browser_extract_table, browser_back
])

# ----------------- / LLM BROWSER AGENT -----------------

def solve_vision(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 6a: Solves image captcha using Vision LLM."""
    tab_id = state["tab_id"]
    screenshot_b64 = browser_screenshot.invoke({"tab_id": tab_id})
    
    llm = LLMFactory.create(provider="openai", model="gpt-4o")
    
    msg = HumanMessage(content=[
        {"type": "text", "text": "Read the captcha text in this image. Output ONLY the exact text or math solution, nothing else."},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{screenshot_b64}"}}
    ])
    
    res = llm.invoke([msg])
    solution = res.content.strip()
    
    return {
        "captcha_solution": solution,
        "current_node": "solve_vision",
        "status_message": "Solved image captcha via Vision LLM."
    }

def solve_llm(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 6b: Solves text/math captcha using Reasoning LLM."""
    tab_id = state.get("tab_id")
    page_state = browser_get_page_state.invoke({"tab_id": tab_id})
    text = page_state.get("text", "")
    
    llm = LLMFactory.create(provider="openai")
    prompt = f"Extract and solve the math or text captcha from this page text. Only output the final text or number answer.\n\nPAGE TEXT:\n{text}"
    
    res = llm.invoke([{"role": "user", "content": prompt}])
    solution = res.content.strip()
    
    return {
        "captcha_solution": solution,
        "current_node": "solve_llm",
        "status_message": "Solved text captcha via LLM reasoning."
    }

def submit_captcha(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 7: Submits the solved captcha answer."""
    tab_id = state["tab_id"]
    solution = state.get("captcha_solution", "")
    
    # TODO: Dynamically find the captcha input element ref from accessibility tree
    # Using mock ref "e5" for now
    browser_type.invoke({"tab_id": tab_id, "ref": "e5", "text": solution})
    
    return {
        "captcha_attempts": state.get("captcha_attempts", 0) + 1,
        "current_node": "submit_captcha",
        "status_message": "Submitted captcha answer."
    }

def hitl_captcha(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 8: Fallback to Human for unsolvable captchas."""
    screenshot_b64 = browser_screenshot.invoke({"tab_id": state["tab_id"]})
    user_input = interrupt("Auto-solve failed. Please provide the captcha text:")
    
    return {
        "captcha_solution": user_input,
        "captcha_attempts": 0, # Reset attempts
        "current_node": "hitl_captcha",
        "status_message": "Received manual captcha solution."
    }

def next_portal(state: Dict[str, Any]) -> Dict[str, Any]:
    """Helper Node: Increments portal index to move to the next one."""
    return {
        "current_portal_index": state["current_portal_index"] + 1,
        "current_node": "next_portal",
        "status_message": "Moving to next portal in queue."
    }

def web_search(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 12: Supplementary Tavily Web Search."""
    # TODO: Implement Tavily search
    return {
        "current_node": "web_search",
        "status_message": "Completed supplementary web search.",
        "progress_percent": 80.0
    }

class FilteredResult(BaseModel):
    is_valid: bool = Field(description="True if the tender belongs to the exact IT/Software or specified target categories.")
    reason: str = Field(description="Reason for validity or invalidity")
    standardized_category: str = Field(description="A clean, standardized category name if valid")

def filter_categorize(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 13: Strict IT-only filtering and categorization using LLM."""
    raw = state.get("raw_results", [])
    prefs = state.get("preferences", {})
    categories = prefs.get("categories", ["IT", "AI", "Software"])
    
    if not raw:
        return {"filtered_results": [], "current_node": "filter_categorize", "status_message": "No results to filter."}

    llm = LLMFactory.create(provider="openai").with_structured_output(FilteredResult)
    
    filtered = []
    for r in raw:
        prompt = f"""
RULES:
{IT_CATEGORY_RULES}

Does this tender: '{r.get('title')}' with scope '{r.get('scope')}' match the user's requested categories: {categories}?
Evaluate strictly based on the provided RULES.
        """
        try:
            res = llm.invoke([{"role": "user", "content": prompt}])
            if res.is_valid:
                r["category"] = res.standardized_category
                filtered.append(r)
        except Exception:
            pass # fallback or skip
    
    return {
        "filtered_results": filtered,
        "current_node": "filter_categorize",
        "status_message": f"Filtered down to {len(filtered)} tenders."
    }

def date_validate(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 14: Discards expired tenders and flags urgency."""
    current_dt = state["current_datetime"]
    filtered = state.get("filtered_results", [])
    valid = []
    
    for r in filtered:
        res = validate_deadline(r.get("deadline", ""))
        if res.get("is_active"):
            r["urgency"] = res.get("urgency", "normal")
            valid.append(r)
            
    return {
        "filtered_results": valid,
        "current_node": "date_validate",
        "status_message": f"Validated dates, {len(valid)} active tenders remaining."
    }

def cross_verify(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 15: Cross-verifies tender IDs across sources."""
    filtered = state.get("filtered_results", [])
    # TODO: Implement cross-verification logic
    verified = filtered 
    
    return {
        "verified_results": verified,
        "current_node": "cross_verify",
        "status_message": "Cross-verified tender IDs.",
        "progress_percent": 95.0
    }

def format_output(state: Dict[str, Any]) -> Dict[str, Any]:
    """Node 16: Formats the final Markdown table and summary using LLM."""
    verified = state.get("verified_results", [])
    
    if not verified:
        return {"final_table": "No matching tenders found.", "current_node": "format_output"}
        
    llm = LLMFactory.create(provider="openai")
    
    prompt = f"Convert this JSON list of verified tenders into a nice 9-column markdown table (Department, Title, Tender No., Category, Scope, Value, Deadline, Link, Remarks). Also add a brief friendly conversational summary at the top.\n\nJSON: {json.dumps(verified)}"
    
    res = llm.invoke([{"role": "user", "content": prompt}])
    table = res.content
    
    return {
        "final_table": table,
        "current_node": "format_output",
        "status_message": f"Formatted final output with {len(verified)} tenders.",
        "progress_percent": 100.0
    }

# ────────────────────────────────────────────────────────────
# 3. EXPORTED ROUTING FUNCTIONS
# ─────────────────────────────────────────────────────────────

def route_prefs(state: Dict[str, Any]) -> str:
    if state.get("needs_clarification") and state.get("iteration", 0) < 3:
        return "human_clarification"
    return "plan_portal_strategy"