import os
from typing import TypedDict
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI

# Load environment variables from .env file
load_dotenv()

class GraphState(TypedDict):
    messages: list[str]
    output: str

llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    api_key=os.getenv("OPENAI_API_KEY")
)

def first_node(state: GraphState) -> GraphState:
    print("📍 Executing: first_node")
    state["messages"].append("Hello,")
    return state

def world_node(state: GraphState) -> GraphState:
    """Second node: adds 'World'"""
    print("📍 Executing: world_node")
    state["messages"].append("World")
    return state

def llm_node(state: GraphState) -> GraphState:
    """Third node: uses OpenAI to create a friendly message"""
    print("📍 Executing: llm_node")

    # Combine messages
    combined = " ".join(state["messages"])

    # Ask OpenAI to make it more interesting
    response = llm.invoke(
        f"Take this simple phrase: '{combined}' and turn it into a warm, "
        f"friendly greeting message (1-2 sentences max)"
    )

    # Store the output
    state["output"] = response.content if hasattr(response, 'content') else str(response)
    return state

def create_graph():
    """Creates the state graph for the Hello World example."""
    graph = StateGraph(GraphState)

    # Add nodes to graph (using function references directly)
    graph.add_node("first_node", first_node)
    graph.add_node("world_node", world_node)
    graph.add_node("llm_node", llm_node)

    # Define edges (using node names as strings)
    graph.set_entry_point("first_node")
    graph.add_edge("first_node", "world_node")
    graph.add_edge("world_node", "llm_node")
    graph.add_edge("llm_node", END)

    return graph.compile()

def main():
    """Main function to run the Hello World state graph."""
    app = create_graph()

    # Initial state
    initial_state = {
        "messages": [],
        "output": ""
    }
    
    print("⚙️  Running workflow...\n")
    result = app.invoke(initial_state)

    print("\n" + "="*50)
    print("📊 RESULTS")
    print("="*50)
    print(f"Messages collected: {result['messages']}")
    print(f"\nFinal output: {result['output']}")
    print("="*50)

if __name__ == "__main__":
    main()
