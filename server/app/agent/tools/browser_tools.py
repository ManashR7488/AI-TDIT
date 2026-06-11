
# Implement all 9 LangChain @tool functions wrapping PinchTab: browser_open, browser_click, browser_type, browser_select, browser_scroll, browser_screenshot, browser_extract_table, browser_get_page_state, browser_back.
# Acceptance Criteria
# All 9 tools defined with proper type hints and docstrings
# Each tool calls PinchTab REST API and returns structured data
# browser_screenshot returns base64 PNG
# browser_extract_table returns list[dict]
# HTTP errors handled gracefully with fallback messages

from __future__ import annotations

import base64
from typing import Any

import requests
from langchain.tools import tool
from pydantic import Field, BaseModel
from app.config.config  import Settings


class PinchTabError(Exception):
    """Raised when PinchTab returns an error."""


class PinchTabClient:
    """
    Tab-oriented PinchTab client.

    Workflow:
        instance_id = client.create_instance()
        tab_id = client.open_tab(instance_id, "https://example.com")
        snapshot = client.snapshot(tab_id)
        client.click(tab_id, "e5")
    """

    def __init__(
        self,
        base_url: str = "http://localhost:9867",
        timeout: int = 30,
        api_key: str | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        self.session = requests.Session()
        # print(f"api_key: {api_key}")
        if api_key:
            self.session.headers.update(
                {"Authorization": f"Bearer {api_key}"}
            )

    # ------------------------------------------------------------------
    # Internal Helpers
    # ------------------------------------------------------------------

    def _get(self, path: str, **kwargs) -> Any:
        try:
            resp = self.session.get(
                f"{self.base_url}{path}",
                timeout=self.timeout,
                **kwargs,
            )
            resp.raise_for_status()

            if "application/json" in resp.headers.get(
                "Content-Type", ""
            ):
                return resp.json()

            return resp.content

        except requests.RequestException as exc:
            raise PinchTabError(str(exc)) from exc

    def _post(self, path: str, payload: dict | None = None) -> Any:
        try:
            resp = self.session.post(
                f"{self.base_url}{path}",
                json=payload or {},
                timeout=self.timeout,
            )
            resp.raise_for_status()

            if resp.content:
                return resp.json()

            return {}

        except requests.RequestException as exc:
            raise PinchTabError(str(exc)) from exc

    # ------------------------------------------------------------------
    # Health
    # ------------------------------------------------------------------

    def health(self) -> dict:
        return self._get("/health")

    # ------------------------------------------------------------------
    # Instance Management
    # ------------------------------------------------------------------

    def create_instance(
        self,
        headless: bool = True,
        profile_id: str | None = None,
    ) -> str:
        payload = {
            "mode": "headless" if headless else "headed"
        }

        if profile_id:
            payload["profileId"] = profile_id

        result = self._post("/instances/start", payload)

        return result["id"]

    def stop_instance(self, instance_id: str) -> dict:
        return self._post(
            f"/instances/{instance_id}/stop"
        )

    # ------------------------------------------------------------------
    # Tabs
    # ------------------------------------------------------------------

    def open_tab(
        self,
        instance_id: str,
        url: str,
    ) -> str:
        result = self._post(
            f"/instances/{instance_id}/tabs/open",
            {"url": url},
        )

        return (
            result.get("tabId")
            or result.get("id")
        )

    def list_tabs(
        self,
        instance_id: str,
    ) -> list[dict]:
        return self._get(
            f"/instances/{instance_id}/tabs"
        )

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------

    def navigate(
        self,
        tab_id: str,
        url: str,
    ) -> dict:
        return self._post(
            f"/tabs/{tab_id}/navigate",
            {"url": url},
        )

    # ------------------------------------------------------------------
    # Extraction
    # ------------------------------------------------------------------

    def snapshot(
        self,
        tab_id: str,
        interactive: bool = True,
        compact: bool = True,
    ) -> dict:
        return self._get(
            f"/tabs/{tab_id}/snapshot"
            f"?interactive={str(interactive).lower()}"
            f"&compact={str(compact).lower()}"
        )

    def text(
        self,
        tab_id: str,
        mode: str = "raw",
    ) -> dict:
        return self._get(
            f"/tabs/{tab_id}/text?mode={mode}"
        )

    def screenshot_base64(
        self,
        tab_id: str,
    ) -> str:
        image_bytes = self._get(
            f"/tabs/{tab_id}/screenshot?raw=true"
        )

        return base64.b64encode(
            image_bytes
        ).decode("utf-8")

    # ------------------------------------------------------------------
    # Generic Action Surface
    # ------------------------------------------------------------------

    def action(
        self,
        tab_id: str,
        kind: str,
        **kwargs,
    ) -> dict:
        payload = {
            "kind": kind,
            **kwargs,
        }

        return self._post(
            f"/tabs/{tab_id}/action",
            payload,
        )

    # ------------------------------------------------------------------
    # High-Level Actions
    # ------------------------------------------------------------------

    def Click(
        self,
        tab_id: str,
        ref: str,
    ) -> dict:
        return self.action(
            tab_id,
            "click",
            ref=ref,
        )

    def Type(
        self,
        tab_id: str,
        ref: str,
        text: str,
    ) -> dict:
        return self.action(
            tab_id,
            "type",
            ref=ref,
            text=text,
        )

    def Fill(
        self,
        tab_id: str,
        ref: str,
        text: str,
    ) -> dict:
        return self.action(
            tab_id,
            "fill",
            ref=ref,
            text=text,
        )

    def Select(
        self,
        tab_id: str,
        ref: str,
        value: str,
    ) -> dict:
        return self.action(
            tab_id,
            "select",
            ref=ref,
            text=value,
        )

    def Scroll(
        self,
        tab_id: str,
        delta_y: int = 500,
    ) -> dict:
        return self.action(
            tab_id,
            "scroll",
            deltaY=delta_y,
        )

    def Press(
        self,
        tab_id: str,
        key: str,
    ) -> dict:
        return self.action(
            tab_id,
            "press",
            key=key,
        )

    def back(
        self,
        tab_id: str,
    ) -> dict:
        return self.Press(
            tab_id,
            "Alt+Left"
        )


client = PinchTabClient(api_key=Settings.PINCHTAB_TOKEN)


class BrowserOpenArgs(BaseModel):
    instance_id: str = Field(..., description="The PinchTab instance ID.")
    url: str = Field(..., description="The URL to open.")

@tool("browser_open", description="Open a new browser tab with the specified URL.", args_schema=BrowserOpenArgs)
def browser_open(instance_id: str, url: str) -> str:
    """
    Open a new browser tab with the specified URL.

    Args:
        instance_id: The PinchTab instance ID.
        url: The URL to open.

    Returns:
        The ID of the newly opened tab.
    """
    return client.open_tab(instance_id, url)


class BrowserClickArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to interact with.")
    ref: str = Field(..., description="The reference ID of the element to click.")

@tool("browser_click", description="Click an element on the page.", args_schema=BrowserClickArgs)
def browser_click(tab_id: str, ref: str) -> dict:
    """
    Click an element on the page.

    Args:
        tab_id: The ID of the tab to interact with.
        ref: The reference ID of the element to click.

    Returns:
        The result of the click action.
    """
    try:
        return client.Click(tab_id, ref)
    except PinchTabError as e:
        return {"error": str(e)}


class BrowserTypeArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to interact with.")
    ref: str = Field(..., description="The reference ID of the element to type into.")
    text: str = Field(..., description="The text to type.")

@tool("browser_type", description="Type text into an input field.", args_schema=BrowserTypeArgs)
def browser_type(tab_id: str, ref: str, text: str) -> dict:
    """
    Type text into an input field.

    Args:
        tab_id: The ID of the tab to interact with.
        ref: The reference ID of the element to type into.
        text: The text to type.

    Returns:
        The result of the type action.
    """
    try:
        return client.Type(tab_id, ref, text)
    except PinchTabError as e:
        return {"error": str(e)}


class BrowserSelectArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to interact with.")
    ref: str = Field(..., description="The reference ID of the select element.")
    value: str = Field(..., description="The value to select.")

@tool("browser_select", description="Select a value from a dropdown.", args_schema=BrowserSelectArgs)
def browser_select(tab_id: str, ref: str, value: str) -> dict:
    """
    Select a value from a dropdown.

    Args:
        tab_id: The ID of the tab to interact with.
        ref: The reference ID of the select element.
        value: The value to select.

    Returns:
        The result of the select action.
    """
    try:
        return client.Select(tab_id, ref, value)
    except PinchTabError as e:
        return {"error": str(e)}


class BrowserScrollArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to interact with.")
    delta_y: int = Field(500, description="The amount to scroll vertically (positive for down, negative for up).")

@tool("browser_scroll", description="Scroll the page vertically.", args_schema=BrowserScrollArgs)
def browser_scroll(tab_id: str, delta_y: int = 500) -> dict:
    """
    Scroll the page vertically.

    Args:
        tab_id: The ID of the tab to interact with.
        delta_y: The amount to scroll vertically (positive for down, negative for up).

    Returns:
        The result of the scroll action.
    """
    try:
        return client.Scroll(tab_id, delta_y)
    except PinchTabError as e:
        return {"error": str(e)}


class BrowserScreenshotArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to capture.")

@tool("browser_screenshot", description="Take a screenshot of the current page.", args_schema=BrowserScreenshotArgs)
def browser_screenshot(tab_id: str) -> str:
    """
    Take a screenshot of the current page.

    Args:
        tab_id: The ID of the tab to capture.

    Returns:
        A base64-encoded PNG image of the screenshot.
    """
    return client.screenshot_base64(tab_id)


# this is a placeholder implementation. The actual parsing logic would depend on the structure of the text data returned by PinchTab.

class BrowserExtractTableArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to extract from.")

@tool("browser_extract_table", description="Extract tables from the current page.", args_schema=BrowserExtractTableArgs)
def browser_extract_table(tab_id: str) -> list[dict]:
    """
    Extract tables from the current page.

    Args:
        tab_id: The ID of the tab to extract from.
    Returns:
        A list of tables, where each table is represented as a list of dictionaries (rows).
    """
    try:
        text_data = client.text(tab_id, mode="structured")
    except PinchTabError as e:
        return [{"error": f"Failed to extract table: {str(e)}"}]

    # This is a placeholder. The actual implementation would depend on the structure of text_data.
    # You would need to parse text_data to extract tables and convert them into the desired format.
    tables = []  # Replace with actual parsing logic

    return tables


# this tool is also need to compleat properly
class BrowserGetPageStateArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to query.")

@tool("browser_get_page_state", description="Get the current state of the page.", args_schema=BrowserGetPageStateArgs)
def browser_get_page_state(tab_id: str) -> dict:
    """
    Get the current state of the page, including URL, title, and DOM snapshot.

    Args:
        tab_id: The ID of the tab to query.
    Returns:
        A dictionary containing the page state information.
    """
    try:
        snapshot = client.snapshot(tab_id)
        text = client.text(tab_id, mode="raw")
    except PinchTabError as e:
        return {"error": str(e), "snapshot": "", "text": ""}

    return dict(
        snapshot=snapshot,
        text=text
    )


class BrowserBackArgs(BaseModel):
    tab_id: str = Field(..., description="The ID of the tab to navigate.")

@tool("browser_back", description="Navigate back in the browser history.", args_schema=BrowserBackArgs)
def browser_back(tab_id: str) -> dict:
    """
    Navigate back in the browser history.

    Args:
        tab_id: The ID of the tab to navigate.
    Returns:
        The result of the back action.
    """    
    try:
        return client.back(tab_id)
    except PinchTabError as e:
        return {"error": str(e)}


