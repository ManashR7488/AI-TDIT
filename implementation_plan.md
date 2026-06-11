# AI Tender Finder — Full Implementation Plan

> **Goal:** Transform the current prototype into an autonomous, browser-driven AI tender discovery system that searches 50+ government portals, navigates multi-step UIs, solves captchas, filters by relevance and date, and streams live progress to a React dashboard.

---

## 1. System Architecture Overview

```mermaid
graph TB
    subgraph Client ["Client (React + Vite)"]
        UI[Dashboard UI]
        Chat[Chat Sidebar]
        BrowserView[Live Browser Panel]
        ResultsTable[Tender Results Table]
        Store[Zustand Stores]
    end

    subgraph Server ["Server (FastAPI + LangGraph)"]
        API[FastAPI SSE Endpoints]
        Agent[LangGraph Agent Graph]
        
        subgraph Nodes ["Agent Nodes"]
            N1[Extract Preferences]
            N2[Human Clarification — HITL]
            N3[Plan Portal Strategy]
            N4[Browser Navigation Loop]
            N5[Filter & Categorize]
            N6[Cross-Verify]
            N7[Format Output]
        end
        
        subgraph Tools ["Agent Tools"]
            T1[PinchTab Browser Tools]
            T2[Captcha Solver — Vision LLM]
            T3[Tavily Web Search]
            T4[Date Validator]
        end
        
        Memory[(Session Memory — SQLite/Postgres)]
    end

    subgraph External ["External Services"]
        PT[PinchTab Binary — Chrome Control]
        Chrome[Headless Chrome]
        Portals[50+ Govt Portals]
        VisionLLM[Vision LLM — GPT-4o / Gemini]
        LLM[Reasoning LLM — Groq / Claude]
    end

    UI <-->|SSE + REST| API
    Chat -->|User Message| API
    API <-->|Events| Agent
    Agent --> Nodes
    Agent --> Tools
    T1 <-->|REST API| PT
    PT <-->|CDP| Chrome
    Chrome <-->|HTTP| Portals
    T2 -->|Image| VisionLLM
    Agent <-->|Checkpoint| Memory
    BrowserView <--|Screenshot Stream| API
    ResultsTable <--|Tender Data Stream| API
```

---

## 2. Current State vs. Target State

### What Exists Today

| Component | Status | Notes |
|:---|:---|:---|
| [agent.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/agent.py) | ⚠️ Prototype | Linear 6-node graph. No browser. Date hardcoded in queries only. |
| [tools.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/tools.py) | ⚠️ Placeholder | All 5 portal tools return mock data. No real scraping. |
| [main.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/main.py) | ✅ Working | SSE streaming + HITL resume endpoints functional. |
| [prompts.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/prompts.py) | ⚠️ Incomplete | No date injection. No browser-navigation instructions. |
| [models.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/models.py) | ✅ Good | `TenderPreference` and `TenderResult` Pydantic models are well-defined. |
| [ChatSidebar.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/components/ChatSidebar/ChatSidebar.jsx) | ⚠️ UI-Only | Beautiful UI but not connected to backend SSE. |
| [Tenders.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/pages/Tender/Tenders.jsx) | ❌ Empty | Placeholder `<div>Tenders</div>`. |
| [Layout.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/pages/Layout/Layout.jsx) | ✅ Good | Resizable split-panel layout ready. |
| [chatStore.js](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/store/chatStore.js) | ❌ Empty | Only `chats: []`. |

### What We Are Building

| Capability | Description |
|:---|:---|
| **Autonomous Browser Agent** | Agent navigates portals using PinchTab, clicks filters, traverses pagination, extracts data |
| **Vision Captcha Solver** | Detects captchas (image or text), solves via Vision LLM or LLM reasoning, enters answer |
| **Date-Aware Filtering** | Injects real-time clock into every LLM call; discards expired tenders |
| **Cross-Verification** | Validates tender IDs across multiple sources to confirm active status |
| **Live Browser Stream** | User watches the agent navigate portals in real-time via screenshot feed |
| **Structured Output** | 9-column table with category, value, deadline, strategic remarks |

---

## 3. Agent Workflow Design

### 3.1 Enhanced Agent State

The state is the agent's "working memory" that persists across all nodes via LangGraph's checkpointer.

```python
class AgentState(TypedDict):
    # ── Conversation ──
    messages:               Annotated[list, add_messages]
    
    # ── User Intent ──
    preferences:            Optional[dict]        # Parsed from user message
    needs_clarification:    bool
    clarification_question: Optional[str]
    iteration:              int                    # HITL loop counter (max 3)
    
    # ── Temporal Context ──
    current_datetime:       str                    # ISO format, injected at start
    timezone:               str                    # "Asia/Kolkata"
    
    # ── Search Strategy ──
    portal_queue:           list[dict]             # [{name, url, strategy, priority}]
    portals_visited:        list[str]              # URLs already processed
    search_queries:         list[str]              # For Tavily web search
    
    # ── Browser Session ──
    browser_session_id:     Optional[str]          # PinchTab session ID
    current_url:            Optional[str]          # Where the browser is now
    current_page_summary:   Optional[str]          # Accessibility tree summary
    navigation_history:     list[dict]             # [{url, action, timestamp}]
    captcha_attempts:       int                    # Retry counter per portal
    
    # ── Results Pipeline ──
    raw_results:            list[dict]             # Everything found (unfiltered)
    filtered_results:       list[dict]             # IT/AI only, date-validated
    verified_results:       list[dict]             # Cross-verified across sources
    final_table:            Optional[str]          # Rendered Markdown output
    
    # ── Streaming Progress ──
    current_node:           Optional[str]
    status_message:         Optional[str]
```

### 3.2 Graph Node Flow

```mermaid
graph TD
    START((START)) --> InjectClock[Inject Current Date/Time]
    InjectClock --> ExtractPrefs[Extract User Preferences]
    
    ExtractPrefs --> RoutePrefs{Needs Clarification?}
    RoutePrefs -- Yes --> HITL[Human Clarification — HITL Interrupt]
    HITL --> ExtractPrefs
    RoutePrefs -- No --> PlanStrategy[Plan Portal Strategy]
    
    PlanStrategy --> PortalLoop{Next Portal in Queue?}
    
    subgraph BrowserLoop ["Browser Navigation Loop (per portal)"]
        PortalLoop -- Yes --> OpenPortal[Open Portal URL]
        OpenPortal --> AnalyzePage[Analyze Page — Accessibility Tree]
        AnalyzePage --> HasCaptcha{Captcha Detected?}
        HasCaptcha -- Yes/Image --> SolveVision[Vision LLM Solve]
        HasCaptcha -- Yes/Text --> SolveLLM[LLM Reasoning Solve]
        HasCaptcha -- No --> ApplyFilters
        SolveVision --> SubmitCaptcha[Submit Captcha Answer]
        SolveLLM --> SubmitCaptcha
        SubmitCaptcha --> CaptchaOK{Success?}
        CaptchaOK -- No, retry < 2 --> AnalyzePage
        CaptchaOK -- No, retry >= 2 --> HITLCaptcha[HITL — Ask User to Solve]
        HITLCaptcha --> SubmitCaptcha
        CaptchaOK -- Yes --> ApplyFilters[Apply Filters via Browser]
        ApplyFilters --> ExtractData[Extract Tender Table Data]
        ExtractData --> HasNextPage{More Pages / Results?}
        HasNextPage -- Yes --> NavigateNext[Click Next Page]
        NavigateNext --> ExtractData
        HasNextPage -- No --> PortalLoop
    end
    
    PortalLoop -- No more portals --> WebSearch[Tavily Web Search — Supplementary]
    WebSearch --> FilterCategorize[Filter & Categorize — LLM]
    FilterCategorize --> DateValidate[Date Validation — Discard Expired]
    DateValidate --> CrossVerify[Cross-Verify Tender IDs]
    CrossVerify --> FormatOutput[Format 9-Column Table]
    FormatOutput --> END((END))
```

### 3.3 Node Descriptions

| # | Node | Purpose | Key Logic |
|:--|:-----|:--------|:----------|
| 0 | **Inject Clock** | Sets `current_datetime` and `timezone` | `datetime.now(ZoneInfo("Asia/Kolkata"))` |
| 1 | **Extract Preferences** | Parses user message into structured preferences | LLM extracts departments, categories, value range, deadline window, keywords |
| 2 | **Human Clarification** | Pauses graph if info is missing | `interrupt()` → User provides details → `Command(resume=answer)` |
| 3 | **Plan Portal Strategy** | Builds an ordered queue of portals to visit | Prioritizes high-yield sources (OCAC, CPPP) first. Assigns per-portal navigation strategies |
| 4 | **Browser Navigation Loop** | Autonomously navigates each portal | Uses PinchTab tools. Handles captchas, filters, pagination. Extracts tabular data |
| 5 | **Tavily Web Search** | Supplements browser results | Searches for tenders the browser may have missed (PDFs, announcements) |
| 6 | **Filter & Categorize** | Strict IT-only filtering | LLM classifies each result. Rejects civil/electrical/mechanical. Assigns category labels |
| 7 | **Date Validation** | Removes expired tenders | Compares `bid_deadline` against `current_datetime`. Marks urgency (< 72 hours) |
| 8 | **Cross-Verify** | Confirms tender is still active | Checks if same `tender_no` appears on official portal. Flags canceled/extended tenders |
| 9 | **Format Output** | Renders the final table | 9-column Markdown + category breakdown + portal links. Streams rows as they're built |

---

## 4. Tool Design

### 4.1 PinchTab Browser Tools

> [!IMPORTANT]
> PinchTab is a Go binary that exposes a REST API to control Chrome. It returns the **Accessibility Tree** (~800 tokens) instead of full DOM (~10,000+ tokens), making it extremely efficient for LLM-driven navigation.

```
[NEW] server/claude/browser_tools.py
```

| Tool Function | Input | Output | Description |
|:---|:---|:---|:---|
| `browser_open(url)` | URL string | `{session_id, page_title, accessibility_tree}` | Opens a new page. Returns compact page representation |
| `browser_click(element_id)` | PinchTab element ID (e.g. `e5`) | Updated accessibility tree | Clicks an element. Waits for page state change |
| `browser_type(element_id, text)` | Element ID + text | Updated accessibility tree | Types into an input field |
| `browser_select(element_id, option)` | Element ID + option text | Updated accessibility tree | Selects from dropdown |
| `browser_scroll(direction)` | `"up"` or `"down"` | Updated accessibility tree | Scrolls the page |
| `browser_screenshot()` | None | Base64 PNG string | Full-page or element screenshot |
| `browser_extract_table()` | None | `list[dict]` | Extracts tabular data from the current page |
| `browser_get_page_state()` | None | `{url, title, tree_summary}` | Returns current browser state for LLM context |
| `browser_back()` | None | Updated accessibility tree | Navigates back |

### 4.2 Captcha Solver Tool

```
[NEW] server/claude/captcha_solver.py
```

The agent decides captcha type based on the accessibility tree:

| Captcha Type | Detection Method | Solution Approach |
|:---|:---|:---|
| **Image captcha** | `<img>` near an `<input>` with label containing "captcha" | Screenshot the `<img>` → Send to Vision LLM → Return text |
| **Text/Math captcha** | Plain text like "What is 5 + 3?" visible in the tree | LLM reads the tree and solves it directly via reasoning |
| **reCAPTCHA/hCaptcha** | Detected by iframe src | Attempt audio challenge fallback, or escalate to HITL |

```python
@tool
def solve_captcha(captcha_type: str, element_id: str) -> str:
    """
    Solves a captcha on the current page.
    
    Args:
        captcha_type: "image" | "text" | "audio"
        element_id: PinchTab element ID of the captcha image or text
    
    Returns:
        The solved captcha text to enter into the input field.
    """
```

### 4.3 Date Validation Tool

```
[NEW] server/claude/date_tools.py
```

| Tool Function | Purpose |
|:---|:---|
| `validate_deadline(date_string)` | Parses flexible date formats ("15-Jun-2026", "June 15, 2026", "15/06/2026") and returns `{is_active: bool, days_remaining: int, urgency: "normal" \| "urgent" \| "expired"}` |
| `get_current_context()` | Returns `{date: "2026-06-06", time: "14:53 IST", day: "Friday"}` for system prompt injection |

### 4.4 Existing Tools (Retained)

| Tool | Status | Changes |
|:---|:---|:---|
| `TavilySearchResults` | ✅ Keep | Used for supplementary web search after browser loop |
| `search_odisha_portal` | 🔄 Replace | Replaced by PinchTab browser navigation |
| `search_cppp` | 🔄 Replace | Replaced by PinchTab browser navigation |
| `search_gem_portal` | 🔄 Replace | Replaced by PinchTab browser navigation |
| `search_eprocurement` | 🔄 Replace | Replaced by PinchTab browser navigation |
| `search_psu_sites` | 🔄 Replace | Replaced by PinchTab browser navigation |

---

## 5. Portal Strategy Configuration

```
[NEW] server/claude/portal_config.py
```

A registry of all 50+ portals with navigation strategies:

```python
PORTAL_REGISTRY = [
    {
        "name": "Odisha Govt Tender Portal",
        "url": "https://odisha.gov.in/en/all-tenders",
        "priority": 1,
        "strategy": "table_scan",        # Simple: scan visible table
        "has_captcha": False,
        "has_filters": True,
        "pagination": "page_numbers",
        "notes": "Main aggregated tender listing"
    },
    {
        "name": "CPPP — Central Public Procurement Portal",
        "url": "https://eprocure.gov.in/eprocure/app",
        "priority": 2,
        "strategy": "multi_step_filter",  # Complex: select state, category, then search
        "has_captcha": True,
        "captcha_type": "image",
        "has_filters": True,
        "filter_steps": [
            {"action": "select", "field": "State", "value": "Odisha"},
            {"action": "select", "field": "Category", "value": "Information Technology"},
            {"action": "click", "button": "Search"}
        ],
        "pagination": "next_button"
    },
    {
        "name": "GeM — Government e-Marketplace",
        "url": "https://bidplus.gem.gov.in/bidlists",
        "priority": 3,
        "strategy": "multi_step_filter",
        "has_captcha": False,
        "has_filters": True,
        "pagination": "infinite_scroll"
    },
    {
        "name": "Odisha e-Procurement (GePNIC)",
        "url": "https://tendersodisha.gov.in",
        "priority": 4,
        "strategy": "multi_step_filter",
        "has_captcha": True,
        "captcha_type": "image",
        "has_filters": True,
        "pagination": "next_button"
    },
    {
        "name": "OCAC",
        "url": "https://ocac.in/tender",
        "priority": 5,
        "strategy": "table_scan",
        "has_captcha": False,
        "pagination": "page_numbers"
    },
    # ... 40+ department websites, PSUs, Smart City SPVs
]
```

---

## 6. Memory & Session Persistence

### 6.1 Checkpointer Strategy

| Layer | Technology | Purpose |
|:---|:---|:---|
| **Graph State** | `SqliteSaver` (dev) / `PostgresSaver` (prod) | Saves agent state after every node. Survives server restarts |
| **Browser Session** | PinchTab persistent profiles | Maintains cookies/logins across browser restarts |
| **Conversation Memory** | LangGraph message history (via `thread_id`) | Supports follow-up queries ("Show only cybersecurity ones from those results") |
| **Tender Cache** | SQLite table `tender_cache` | Stores previously found tenders to detect new ones and avoid duplicates |

---

## 7. Date/Time Awareness

### 7.1 System Prompt Injection

Every LLM call will include this dynamic context block:

```
═══════════════════════════════════════════
CURRENT CONTEXT:
  Date:     Saturday, 6 June 2026
  Time:     18:08 IST (Asia/Kolkata)
  ISO:      2026-06-06T18:08:00+05:30
  
TEMPORAL RULES:
  • DISCARD any tender with bid_deadline BEFORE 2026-06-06
  • MARK as "URGENT" if deadline is within 72 hours
  • MARK as "CLOSING SOON" if deadline is within 7 days
  • PREFER recently published tenders (last 30 days)
═══════════════════════════════════════════
```

---

## 8. Streaming & Real-Time Events

### 8.1 SSE Event Types (Backend → Frontend)

Extending the existing SSE infrastructure in [main.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/main.py):

| Event Type | Payload | Purpose |
|:---|:---|:---|
| `thread_id` | `{thread_id}` | Session identifier |
| `node_status` | `{node, status, message}` | Progress updates per node |
| `llm_token` | `{token, node}` | Streaming LLM output |
| `browser_screenshot` | `{image_base64, url, timestamp}` | Live browser view |
| `browser_action` | `{action, element, description}` | What the agent is doing |
| `captcha_detected` | `{type, image_base64}` | Captcha found |
| `captcha_solved` | `{success, answer}` | Auto-solve result |
| `tender_found` | `{index, data}` | Individual tender as it's discovered |
| `table_header` | `{header}` | Table structure |
| `table_row` | `{index, total, row, data}` | Row-by-row streaming |
| `hitl_question` | `{question}` | Agent needs user input |
| `final` | `{table, count}` | Completed results |
| `error` | `{message}` | Error notification |
| `done` | `{}` | Stream complete |

---

## 9. Frontend Architecture

### 9.1 New Component Tree

```
App.jsx
├── Layout.jsx (resizable panels)
│   ├── MainPanel (75%)
│   │   └── Tenders.jsx
│   │       ├── BrowserPanel (live screenshot feed)
│   │       ├── ResultsTable (streaming tender table)
│   │       ├── StatusBar (agent progress + portal indicators)
│   │       └── FilterControls (urgency, category toggles)
│   │
│   └── SidePanel (25%)
│       └── ChatSidebar.jsx
│           ├── MessageList (conversation history)
│           ├── StatusIndicator (agent state: idle/searching/captcha)
│           └── InputForm (connect to /stream endpoint)
│
├── Preferences.jsx
└── Settings.jsx
```

---

## 10. File-Level Change Manifest

### Backend — Server

| Action | File | Description |
|:---|:---|:---|
| **[MODIFY]** | [agent.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/agent.py) | Rewrite graph: new state schema, browser loop, date injection, cross-verification node |
| **[MODIFY]** | [main.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/main.py) | Add `browser_screenshot` SSE event, `/browser/screenshot` endpoint |
| **[MODIFY]** | [prompts.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/prompts.py) | Add date-aware system prompt, browser navigation instructions, categorization rules |
| **[MODIFY]** | [models.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/models.py) | Add `PortalConfig`, `BrowserState`, `CaptchaResult` models |
| **[MODIFY]** | [tools.py](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/claude/tools.py) | Deprecate mock tools. Keep as fallback only |
| **[NEW]** | `server/claude/browser_tools.py` | PinchTab REST API wrapper: open, click, type, screenshot, extract |
| **[NEW]** | `server/claude/captcha_solver.py` | Vision LLM captcha solver + text/math captcha handler |
| **[NEW]** | `server/claude/date_tools.py` | Date parsing, validation, urgency classification |
| **[NEW]** | `server/claude/portal_config.py` | Registry of 50+ portals with navigation strategies |
| **[NEW]** | `server/claude/verification.py` | Cross-verification logic: checks tender_no across sources |
| **[MODIFY]** | [requirements.txt](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/server/requirements.txt) | Add: `Pillow`, `aiosqlite`, `langchain-google-genai` (for Vision), `websockets` |

### Frontend — Client

| Action | File | Description |
|:---|:---|:---|
| **[MODIFY]** | [Tenders.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/pages/Tender/Tenders.jsx) | Full rewrite: split-screen with browser panel + results table |
| **[MODIFY]** | [ChatSidebar.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/components/ChatSidebar/ChatSidebar.jsx) | Wire to `/stream` SSE endpoint. Show messages, agent status, HITL prompts |
| **[MODIFY]** | [chatStore.js](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/store/chatStore.js) | Full state management: messages, streaming, SSE connection |
| **[NEW]** | `client/src/store/tenderStore.js` | Tender results state: list, filters, sorting |
| **[NEW]** | `client/src/store/browserStore.js` | Browser state: screenshot, URL, navigation status |
| **[NEW]** | `client/src/store/agentStore.js` | Agent progress: current node, portal, status |
| **[NEW]** | `client/src/components/BrowserPanel/BrowserPanel.jsx` | Live screenshot viewer with URL bar and status indicator |
| **[NEW]** | `client/src/components/ResultsTable/ResultsTable.jsx` | Streaming tender table with category badges and urgency markers |
| **[NEW]** | `client/src/components/StatusBar/StatusBar.jsx` | Portal-by-portal progress tracker |
| **[NEW]** | `client/src/services/sseClient.js` | Reusable SSE connection manager with auto-reconnect |
| **[MODIFY]** | [Layout.jsx](file:///d:/MANASH/E-SQUARE/06.%20Ai%20Tender%20Finder/client/src/pages/Layout/Layout.jsx) | Adjust panel ratios for new dashboard layout |

---

## 11. Implementation Phases

### Phase 1: Foundation (Browser Core + Date Logic)
- [ ] Install and configure PinchTab binary
- [ ] Create `browser_tools.py` with PinchTab REST wrapper
- [ ] Create `date_tools.py` with date parsing and validation
- [ ] Create `portal_config.py` with initial 10 portals
- [ ] Update `prompts.py` with date-aware system prompt
- [ ] Update `requirements.txt`

### Phase 2: Agent Rewrite (LangGraph v2)
- [ ] Redesign `AgentState` with new schema
- [ ] Implement `inject_clock` node
- [ ] Implement `plan_portal_strategy` node
- [ ] Implement browser navigation loop (the core loop)
- [ ] Implement `filter_and_categorize` with strict rules
- [ ] Implement `date_validate` node
- [ ] Replace `MemorySaver` with `SqliteSaver`
- [ ] Wire captcha detection into the loop

### Phase 3: Captcha Solver
- [ ] Create `captcha_solver.py`
- [ ] Implement image captcha → Vision LLM pipeline
- [ ] Implement text/math captcha → LLM reasoning
- [ ] Implement retry logic (2 attempts → HITL fallback)
- [ ] Test against CPPP and e-Procurement captchas

### Phase 4: Frontend Dashboard
- [ ] Create `sseClient.js` service
- [ ] Create Zustand stores (tender, browser, agent)
- [ ] Build `BrowserPanel.jsx` (screenshot viewer)
- [ ] Build `ResultsTable.jsx` (streaming table)
- [ ] Build `StatusBar.jsx` (progress tracker)
- [ ] Rewrite `Tenders.jsx` (dashboard layout)
- [ ] Wire `ChatSidebar.jsx` to SSE

### Phase 5: Cross-Verification & Polish
- [ ] Create `verification.py`
- [ ] Expand `portal_config.py` to all 50+ portals
- [ ] Add error recovery and retry logic
- [ ] Performance optimization (parallel portal visits)
- [ ] End-to-end testing with live portals

---

## 12. Verification Plan

### Automated Tests
1. **Unit test** `date_tools.py`: Parse 10+ date formats, validate expiry logic
2. **Unit test** `captcha_solver.py`: Mock Vision LLM responses, verify retry logic
3. **Integration test**: Run agent against Odisha Portal (table_scan strategy)
4. **Integration test**: Run agent against CPPP (multi_step_filter with captcha)
5. **SSE test**: Verify all event types stream correctly to a test client

### Manual Verification
1. User watches live browser panel as agent navigates OCAC tender page
2. Verify expired tenders are NOT shown in results
3. Verify civil/electrical tenders are filtered out
4. Confirm cross-verification flags a canceled tender correctly
5. Test HITL captcha fallback by intentionally sending wrong captcha answer
