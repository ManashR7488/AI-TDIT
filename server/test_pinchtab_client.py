import sys
import os
import base64

# Add the 'server' directory to the Python path so 'app' can be imported
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app.agent.tools.browser_tools import client, PinchTabError

# Session state to persist during the test loop
session = {
    "instance_id": None,
    "tab_id": None
}

def print_menu():
    print("\n" + "="*40)
    print("  PinchTab Client - Interactive Test")
    print("="*40)
    print(f"  Instance ID: {session['instance_id'] or 'None'}")
    print(f"  Tab ID:      {session['tab_id'] or 'None'}")
    print("-" * 40)
    print("  1. Health Check")
    print("  2. Create Instance (Headed - for visual testing)")
    print("  3. Open Tab (Requires URL)")
    print("  4. Get Snapshot (Accessibility Tree)")
    print("  5. Get Page Text (Raw)")
    print("  6. Take Screenshot (Saves to screenshot.png)")
    print("  7. Click Element (Requires ref)")
    print("  8. Type Text (Requires ref & text)")
    print("  9. Scroll Down")
    print(" 10. Navigate Back")
    print(" 11. Stop Instance")
    print("  0. Exit")
    print("="*40)

def handle_health():
    try:
        status = client.health()
        print(f"\n✅ Health Status: {status}")
    except PinchTabError as e:
        print(f"\n❌ Health Check Failed: {e}")

def handle_create_instance():
    try:
        # Use headless=False so you can visually see the browser during testing
        print("\nStarting browser instance (headed mode)...")
        instance_id = client.create_instance(headless=False)
        session["instance_id"] = instance_id
        print(f"✅ Instance Created! ID: {instance_id}")
    except PinchTabError as e:
        print(f"\n❌ Failed to create instance: {e}")

def handle_open_tab():
    if not session["instance_id"]:
        print("\n⚠️  Please create an instance first (Option 2).")
        return
    
    url = input("Enter URL to open: ").strip()
    if not url:
        print("⚠️  URL cannot be empty.")
        return

    try:
        tab_id = client.open_tab(session["instance_id"], url)
        session["tab_id"] = tab_id
        print(f"✅ Tab Opened! Tab ID: {tab_id}")
    except PinchTabError as e:
        print(f"\n❌ Failed to open tab: {e}")

def handle_snapshot():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    try:
        snapshot = client.snapshot(session["tab_id"])
        print("\n--- Accessibility Tree Snapshot ---")
        # Pretty print the JSON snapshot
        import json
        print(json.dumps(snapshot, indent=2))
        print("-----------------------------------")
    except PinchTabError as e:
        print(f"\n❌ Failed to get snapshot: {e}")

def handle_text():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    try:
        text_data = client.text(session["tab_id"], mode="raw")
        print("\n--- Page Text ---")
        print(text_data.get("text", text_data) if isinstance(text_data, dict) else text_data)
        print("-----------------")
    except PinchTabError as e:
        print(f"\n❌ Failed to get text: {e}")

def handle_screenshot():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    try:
        b64_img = client.screenshot_base64(session["tab_id"])
        img_data = base64.b64decode(b64_img)
        filename = "screenshot.png"
        with open(filename, "wb") as f:
            f.write(img_data)
        print(f"\n✅ Screenshot saved to {os.path.abspath(filename)}")
    except PinchTabError as e:
        print(f"\n❌ Failed to take screenshot: {e}")

def handle_click():
    if not session["tab_id"]:
        print("\n️  Please open a tab first (Option 3).")
        return
    
    ref = input("Enter element ref (e.g., e5): ").strip()
    if not ref:
        return
    
    try:
        result = client.Click(session["tab_id"], ref)
        print(f"\n✅ Clicked element '{ref}'. Result: {result}")
    except PinchTabError as e:
        print(f"\n❌ Failed to click: {e}")

def handle_type():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    ref = input("Enter element ref (e.g., e10): ").strip()
    text = input("Enter text to type: ").strip()
    if not ref or not text:
        return
    
    try:
        result = client.Type(session["tab_id"], ref, text)
        print(f"\n✅ Typed into '{ref}'. Result: {result}")
    except PinchTabError as e:
        print(f"\n❌ Failed to type: {e}")

def handle_scroll():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    try:
        result = client.Scroll(session["tab_id"], delta_y=500)
        print(f"\n✅ Scrolled down. Result: {result}")
    except PinchTabError as e:
        print(f"\n❌ Failed to scroll: {e}")

def handle_back():
    if not session["tab_id"]:
        print("\n⚠️  Please open a tab first (Option 3).")
        return
    
    try:
        result = client.back(session["tab_id"])
        print(f"\n✅ Navigated back. Result: {result}")
    except PinchTabError as e:
        print(f"\n❌ Failed to navigate back: {e}")

def handle_stop_instance():
    if not session["instance_id"]:
        print("\n️  No active instance to stop.")
        return
    
    try:
        client.stop_instance(session["instance_id"])
        print(f"\n✅ Instance {session['instance_id']} stopped.")
        session["instance_id"] = None
        session["tab_id"] = None
    except PinchTabError as e:
        print(f"\n❌ Failed to stop instance: {e}")

def main():
    print("Starting PinchTab Client Test...")
    
    while True:
        print_menu()
        choice = input("\nSelect an option (0-11): ").strip()
        
        if choice == "1":
            handle_health()
        elif choice == "2":
            handle_create_instance()
        elif choice == "3":
            handle_open_tab()
        elif choice == "4":
            handle_snapshot()
        elif choice == "5":
            handle_text()
        elif choice == "6":
            handle_screenshot()
        elif choice == "7":
            handle_click()
        elif choice == "8":
            handle_type()
        elif choice == "9":
            handle_scroll()
        elif choice == "10":
            handle_back()
        elif choice == "11":
            handle_stop_instance()
        elif choice == "0":
            if session["instance_id"]:
                print("\nCleaning up: Stopping instance before exit...")
                handle_stop_instance()
            print("\nExiting test. Goodbye!")
            break
        else:
            print("\n⚠️  Invalid option. Please try again.")

if __name__ == "__main__":
    main()