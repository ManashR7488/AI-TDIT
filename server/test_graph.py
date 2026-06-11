# server/test_graph.py
import sys
import os

# Ensure the server root is in the Python path so 'app' can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from langgraph.types import Command
from app.agent.agent.agent import graph, AgentState

def get_initial_state() -> dict:
    """Returns a fresh initial state for the agent."""
    return {
        "messages": [],
        "preferences": {},
        "needs_clarification": False,
        "clarification_question": None,
        "iteration": 0,
        "current_datetime": "",
        "timezone": "Asia/Kolkata",
        "portal_queue": [],
        "portals_visited": [],
        "current_portal_index": 0,
        "instance_id": None,
        "tab_id": None,
        "current_url": None,
        "current_page_summary": None,
        "navigation_history": [],
        "captcha_attempts": 0,
        "captcha_type": "none",
        "captcha_solution": None,
        "raw_results": [],
        "filtered_results": [],
        "verified_results": [],
        "final_table": None,
        "current_node": None,
        "status_message": "Initializing...",
        "progress_percent": 0.0
    }

def run_interactive_test():
    print("=" * 60)
    print("  AI Tender Finder Agent - Interactive Terminal Test")
    print("=" * 60)
    print("Type 'exit' or 'quit' to stop the test loop.\n")
    
    state = get_initial_state()

    while True:
        user_input = input("\n[User Input]: ").strip()
        
        if user_input.lower() in ['exit', 'quit', 'q']:
            print("\nExiting test... Goodbye!")
            break
            
        if not user_input:
            continue

        # Append user message to state history
        state["messages"].append({"role": "user", "content": user_input})
        
        print("\n" + "-" * 40)
        print("  Starting Agent Execution...")
        print("-" * 40)
        
        try:
            # Setup configuration with a thread_id for memory
            config = {"configurable": {"thread_id": "test-session-1"}}
            
            # Handle potential interrupts (HITL) by looping until graph completes
            current_input = state
            is_interrupted = True
            
            while is_interrupted:
                is_interrupted = False
                
                # Stream the graph execution with config
                for event in graph.stream(current_input, config=config, stream_mode="updates"):
                    # Check if the graph paused for Human-In-The-Loop (interrupt)
                    if "__interrupt__" in event:
                        is_interrupted = True
                        interrupts = event["__interrupt__"]
                        
                        for interrupt_obj in interrupts:
                            question = interrupt_obj.value
                            print(f"\n🤖 [AGENT ASKS]: {question}")
                            answer = input("👤 [Your Answer]: ").strip()
                            
                            # Prepare Command to resume the graph with user's answer
                            current_input = Command(resume=answer)
                        break  # Break the for-loop to restart the while-loop with Command
                    
                    # Print normal node execution updates
                    for node_name, node_output in event.items():
                        print(f"\n⚙️  [Node Executed: {node_name}]")
                        if "status_message" in node_output:
                            print(f"   📝 Status: {node_output['status_message']}")
                        if "progress_percent" in node_output:
                            print(f"    Progress: {node_output['progress_percent']}%")
                        if "current_portal" in node_output:
                            print(f"   🌐 Portal: {node_output['current_portal']}")
            
            print("\n" + "=" * 40)
            print("  ✅ Agent Execution Completed!")
            print("=" * 40)
            
            # Display final results if available by pulling the final state from memory
            final_state = graph.get_state(config).values
            if final_state.get("final_table"):
                print("\n📋 === FINAL TENDER TABLE ===")
                print(final_state["final_table"])
            else:
                print("No final table generated.")
                print("\n⚠️  No final table was generated in this run.")
                
        except Exception as e:
            print(f"\n❌ [ERROR] An error occurred during execution: {e}")
            import traceback
            traceback.print_exc()
            
        # Reset execution-specific state for the next query, keeping conversation history
        state["portal_queue"] = []
        state["portals_visited"] = []
        state["current_portal_index"] = 0
        state["raw_results"] = []
        state["filtered_results"] = []
        state["verified_results"] = []
        state["final_table"] = None
        state["status_message"] = "Ready for next query..."
        state["progress_percent"] = 0.0

if __name__ == "__main__":
    run_interactive_test()