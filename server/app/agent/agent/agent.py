# server/app/agent/agent/agent.py
from typing import Annotated, Optional, List, Dict, Any, TypedDict
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    
    # Browser & Session
    browser_session_id: Optional[str]  
    tab_id: Optional[str]              
    current_url: Optional[str]
    
    # Strategy
    preferences: Dict[str, Any]
    portal_queue: List[Dict[str, Any]]
    portals_visited: List[str]
    current_portal_index: int
    captcha_attempts: int
    captcha_solution: Optional[str]
    captcha_type: Optional[str]
    navigation_history: List[str]
    
    # Temporal
    current_datetime: Optional[str]
    timezone: Optional[str]
    
    # Results Pipeline
    raw_results: List[Dict[str, Any]]
    filtered_results: List[Dict[str, Any]]
    verified_results: List[Dict[str, Any]]
    final_table: Optional[str]
    
    # Streaming / Progress
    current_node: Optional[str]
    status_message: Optional[str]
    progress_percent: float

from app.agent.agent.agent_nodes import (
    inject_date_time, extract_preferences, human_clarification,
    plan_portal_strategy, init_browser, open_portal, 
    browser_agent, browser_tools_node,
    solve_vision, solve_llm, submit_captcha, hitl_captcha,
    next_portal, web_search, filter_categorize, date_validate, 
    cross_verify, format_output, route_prefs
)

builder = StateGraph(AgentState)

# 1. Add all nodes
builder.add_node("inject_date_time", inject_date_time)
builder.add_node("extract_preferences", extract_preferences)
builder.add_node("human_clarification", human_clarification)
builder.add_node("plan_portal_strategy", plan_portal_strategy)

# Browser Loop Nodes
builder.add_node("init_browser", init_browser)
builder.add_node("open_portal", open_portal)
builder.add_node("browser_agent", browser_agent)
builder.add_node("browser_tools_node", browser_tools_node)
builder.add_node("solve_vision", solve_vision)
builder.add_node("solve_llm", solve_llm)
builder.add_node("submit_captcha", submit_captcha)
builder.add_node("hitl_captcha", hitl_captcha)
builder.add_node("next_portal", next_portal)

# Post-Processing Nodes
builder.add_node("web_search", web_search)
builder.add_node("filter_categorize", filter_categorize)
builder.add_node("date_validate", date_validate)
builder.add_node("cross_verify", cross_verify)
builder.add_node("format_output", format_output)

# 2. Define Edges & Routing
builder.add_edge(START, "inject_date_time")
builder.add_edge("inject_date_time", "extract_preferences")

builder.add_conditional_edges("extract_preferences", route_prefs, {
    "human_clarification": "human_clarification",
    "plan_portal_strategy": "plan_portal_strategy"
})
builder.add_edge("human_clarification", "extract_preferences")

def route_after_plan(state: Dict[str, Any]) -> str:
    if not state.get("browser_session_id"):
        return "init_browser"
    return "open_portal"

builder.add_conditional_edges("plan_portal_strategy", route_after_plan, {
    "init_browser": "init_browser",
    "open_portal": "open_portal"
})

builder.add_edge("init_browser", "open_portal")

def route_open_portal(state: Dict[str, Any]) -> str:
    idx = state.get("current_portal_index", 0)
    queue = state.get("portal_queue", [])
    if idx >= len(queue):
        return "web_search"
    return "browser_agent"

builder.add_conditional_edges("open_portal", route_open_portal, {
    "browser_agent": "browser_agent",
    "web_search": "web_search"
})

def route_browser_agent(state: Dict[str, Any]) -> str:
    if state.get("captcha_type", "none") != "none":
        c_type = state["captcha_type"]
        if c_type == "image":
            return "solve_vision"
        elif c_type == "text":
            return "solve_llm"
    
    messages = state.get("messages", [])
    if messages and messages[-1].tool_calls:
        return "browser_tools_node"
    return "next_portal"

builder.add_conditional_edges("browser_agent", route_browser_agent, {
    "browser_tools_node": "browser_tools_node",
    "solve_vision": "solve_vision",
    "solve_llm": "solve_llm",
    "next_portal": "next_portal"
})

builder.add_edge("browser_tools_node", "browser_agent")

builder.add_edge("solve_vision", "submit_captcha")
builder.add_edge("solve_llm", "submit_captcha")

def route_captcha_ok(state: Dict[str, Any]) -> str:
    attempts = state.get("captcha_attempts", 0)
    if attempts < 2:
        return "browser_agent"
    return "hitl_captcha"

builder.add_conditional_edges("submit_captcha", route_captcha_ok, {
    "browser_agent": "browser_agent",
    "hitl_captcha": "hitl_captcha"
})
builder.add_edge("hitl_captcha", "submit_captcha")

builder.add_edge("next_portal", "open_portal") 

# Post-Processing Pipeline
builder.add_edge("web_search", "filter_categorize")
builder.add_edge("filter_categorize", "date_validate")
builder.add_edge("date_validate", "cross_verify")
builder.add_edge("cross_verify", "format_output")
builder.add_edge("format_output", END)

import os
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

# Setup database path
DB_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "db")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "checkpoints.sqlite")

# Initialize checkpointer
# Ensure thread safety for web server environments
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
memory = SqliteSaver(conn)
memory.setup() # Initialize tables if they don't exist

# 3. Compile the graph with memory
graph = builder.compile(checkpointer=memory)