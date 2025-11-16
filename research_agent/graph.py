"""LangGraph workflow definition for the research agent."""
import logging
from langgraph.graph import StateGraph, END
from research_agent.state import ResearchState
from research_agent.nodes import (
    plan_research,
    search_web,
    analyze_results,
    generate_answer,
    should_continue
)

logger = logging.getLogger(__name__)


def create_research_graph():
    """
    Creates and compiles the research agent workflow graph.

    Graph structure:
    START → plan → search → analyze → [should_continue]
                              ↑              ↓
                              └─── search ←──┘ (if needs more)
                                     ↓
                                  generate → END
    """
    logger.info("🔧 Building research graph")

    # Create the graph
    workflow = StateGraph(ResearchState)

    # Add nodes
    workflow.add_node("plan", plan_research)
    workflow.add_node("search", search_web)
    workflow.add_node("analyze", analyze_results)
    workflow.add_node("generate", generate_answer)

    # Define the flow
    workflow.set_entry_point("plan")

    # plan → search
    workflow.add_edge("plan", "search")

    # search → analyze
    workflow.add_edge("search", "analyze")

    # analyze → conditional (either search again or generate)
    workflow.add_conditional_edges(
        "analyze",
        should_continue,
        {
            "search": "search",  # Loop back to search if needs more info
            "generate": "generate"  # Move to generate if enough info
        }
    )

    # generate → END
    workflow.add_edge("generate", END)

    # Compile the graph
    app = workflow.compile()

    logger.info("✅ Research graph compiled successfully")

    return app
