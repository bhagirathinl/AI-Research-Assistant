"""Node functions for the research agent workflow."""
import logging
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from tavily import TavilyClient
from research_agent.state import ResearchState
from config import settings

logger = logging.getLogger(__name__)

# Initialize clients
llm = ChatOpenAI(
    model=settings.OPENAI_MODEL,
    temperature=0.7,
    api_key=settings.OPENAI_API_KEY
)

tavily_client = TavilyClient(api_key=settings.TAVILY_API_KEY)


def plan_research(state: ResearchState) -> ResearchState:
    """
    Analyzes the question and creates a research plan.
    Generates 2-3 search queries to gather information.
    """
    logger.info("🎯 Planning research for question: %s", state["question"])

    system_prompt = """You are a research planner. Given a question, create 2-3 specific search queries
    that will help gather comprehensive information to answer it.

    Return ONLY a JSON array of search query strings, nothing else.
    Example: ["query 1", "query 2", "query 3"]
    """

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Question: {state['question']}")
    ]

    try:
        response = llm.invoke(messages)
        # Parse the response - expecting a JSON array
        import json
        queries = json.loads(response.content)

        logger.info("📋 Generated %d search queries", len(queries))

        return {
            **state,
            "research_plan": queries,
            "iteration_count": state.get("iteration_count", 0)
        }
    except Exception as e:
        logger.error("Error in plan_research: %s", str(e))
        # Fallback: use the original question
        return {
            **state,
            "research_plan": [state["question"]],
            "iteration_count": state.get("iteration_count", 0)
        }


def search_web(state: ResearchState) -> ResearchState:
    """
    Executes web searches using Tavily API.
    """
    logger.info("🔍 Executing %d searches", len(state["research_plan"]))

    all_results = []

    for query in state["research_plan"]:
        try:
            logger.info("Searching: %s", query)
            response = tavily_client.search(
                query=query,
                max_results=settings.MAX_SEARCH_RESULTS,
                search_depth="advanced"
            )

            # Extract relevant information
            for result in response.get("results", []):
                all_results.append({
                    "query": query,
                    "title": result.get("title", ""),
                    "content": result.get("content", ""),
                    "url": result.get("url", ""),
                    "score": result.get("score", 0)
                })
        except Exception as e:
            logger.error("Search error for query '%s': %s", query, str(e))

    logger.info("✅ Collected %d search results", len(all_results))

    return {
        **state,
        "search_results": all_results
    }


def analyze_results(state: ResearchState) -> ResearchState:
    """
    Analyzes if we have enough information to answer the question.
    """
    logger.info("🤔 Analyzing search results")

    # Simple heuristic: if we have results and haven't iterated too many times
    has_results = len(state.get("search_results", [])) > 0
    iteration_count = state.get("iteration_count", 0)
    max_iterations = settings.MAX_ITERATIONS

    has_enough = has_results and iteration_count < max_iterations

    if not has_enough and iteration_count >= max_iterations:
        logger.warning("⚠️  Reached maximum iterations (%d)", max_iterations)
        has_enough = True  # Force completion

    logger.info("Has enough info: %s (iteration %d/%d)",
                has_enough, iteration_count, max_iterations)

    return {
        **state,
        "has_enough_info": has_enough,
        "iteration_count": iteration_count
    }


def generate_answer(state: ResearchState) -> ResearchState:
    """
    Synthesizes the final answer from search results.
    """
    logger.info("✍️  Generating final answer")

    # Prepare context from search results
    context = "\n\n".join([
        f"Source: {r['title']}\nURL: {r['url']}\nContent: {r['content'][:500]}"
        for r in state.get("search_results", [])[:10]  # Limit to top 10 results
    ])

    system_prompt = """You are a research assistant. Based on the search results provided,
    create a comprehensive, well-structured answer to the user's question.

    Requirements:
    - Be accurate and cite information from the sources
    - Structure your answer clearly with sections if needed
    - Be concise but thorough
    - If information is insufficient, acknowledge limitations
    """

    user_prompt = f"""Question: {state['question']}

Search Results:
{context}

Please provide a comprehensive answer based on the above search results."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    try:
        response = llm.invoke(messages)
        final_answer = response.content

        # Extract unique sources
        sources = list(set([r["url"] for r in state.get("search_results", [])]))

        logger.info("✅ Generated answer (%d chars) with %d sources",
                   len(final_answer), len(sources))

        return {
            **state,
            "final_answer": final_answer,
            "sources": sources[:10]  # Limit to 10 sources
        }
    except Exception as e:
        logger.error("Error generating answer: %s", str(e))
        return {
            **state,
            "final_answer": f"Error generating answer: {str(e)}",
            "sources": []
        }


def should_continue(state: ResearchState) -> str:
    """
    Routing function: decides whether to continue searching or generate answer.
    """
    if state.get("has_enough_info", False):
        return "generate"
    else:
        return "search"
