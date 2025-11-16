"""State definitions for the Research Agent."""
from typing import TypedDict, List, Annotated
from operator import add


class ResearchState(TypedDict):
    """State for the research agent workflow."""

    # Input
    question: str

    # Planning
    research_plan: List[str]  # List of search queries to execute

    # Search results
    search_results: Annotated[List[dict], add]  # Accumulated search results

    # Analysis
    has_enough_info: bool
    iteration_count: int

    # Output
    final_answer: str
    sources: List[str]
