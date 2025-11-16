"""FastAPI application for the Research Agent."""
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import json
import asyncio

from research_agent import create_research_graph
from config import settings

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global graph instance
research_graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown events."""
    global research_graph
    logger.info("🚀 Starting Research Agent API")

    # Initialize the research graph
    research_graph = create_research_graph()
    logger.info("✅ Research graph initialized")

    yield

    logger.info("👋 Shutting down Research Agent API")


# Initialize FastAPI app
app = FastAPI(
    title="Research Agent API",
    description="Multi-step research assistant powered by LangGraph and OpenAI",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


# Request/Response models
class ResearchRequest(BaseModel):
    """Request model for research queries."""
    question: str = Field(..., min_length=5, description="The research question to answer")
    stream: bool = Field(default=False, description="Whether to stream the response")


class ResearchResponse(BaseModel):
    """Response model for research results."""
    question: str
    answer: str
    sources: List[str]
    iterations: int


@app.get("/")
async def root():
    """Serve the UI homepage."""
    index_file = Path(__file__).parent.parent / "static" / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {
        "status": "healthy",
        "service": "Research Agent API",
        "version": "1.0.0",
        "message": "UI not found. Access API docs at /docs"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "graph_initialized": research_graph is not None,
        "config": {
            "openai_model": settings.OPENAI_MODEL,
            "max_search_results": settings.MAX_SEARCH_RESULTS,
            "max_iterations": settings.MAX_ITERATIONS
        }
    }


@app.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    """
    Execute a research query.

    Args:
        request: ResearchRequest containing the question

    Returns:
        ResearchResponse with the answer and sources
    """
    if research_graph is None:
        raise HTTPException(status_code=503, detail="Research graph not initialized")

    logger.info("📥 Received research request: %s", request.question)

    try:
        # Prepare initial state
        initial_state = {
            "question": request.question,
            "research_plan": [],
            "search_results": [],
            "has_enough_info": False,
            "iteration_count": 0,
            "final_answer": "",
            "sources": []
        }

        # Execute the graph
        result = research_graph.invoke(initial_state)

        response = ResearchResponse(
            question=request.question,
            answer=result["final_answer"],
            sources=result.get("sources", []),
            iterations=result.get("iteration_count", 0)
        )

        logger.info("✅ Research completed successfully")
        return response

    except Exception as e:
        logger.error("❌ Error during research: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Research failed: {str(e)}")


@app.post("/research/stream")
async def research_stream(request: ResearchRequest):
    """
    Execute a research query with streaming response.

    Args:
        request: ResearchRequest containing the question

    Returns:
        Streaming response with research progress
    """
    if research_graph is None:
        raise HTTPException(status_code=503, detail="Research graph not initialized")

    logger.info("📥 Received streaming research request: %s", request.question)

    async def event_generator():
        """Generate server-sent events for streaming."""
        try:
            # Prepare initial state
            initial_state = {
                "question": request.question,
                "research_plan": [],
                "search_results": [],
                "has_enough_info": False,
                "iteration_count": 0,
                "final_answer": "",
                "sources": []
            }

            # Stream events from the graph
            yield f"data: {json.dumps({'event': 'start', 'message': 'Research started'})}\n\n"
            await asyncio.sleep(0)

            # Execute graph and stream intermediate states
            for output in research_graph.stream(initial_state):
                for node_name, node_output in output.items():
                    event_data = {
                        'event': 'node_complete',
                        'node': node_name,
                        'data': {
                            'iteration': node_output.get('iteration_count', 0),
                            'has_plan': len(node_output.get('research_plan', [])) > 0,
                            'results_count': len(node_output.get('search_results', [])),
                            'has_answer': len(node_output.get('final_answer', '')) > 0
                        }
                    }
                    yield f"data: {json.dumps(event_data)}\n\n"
                    await asyncio.sleep(0)

            # Get final result
            final_result = research_graph.invoke(initial_state)

            # Send final answer
            final_data = {
                'event': 'complete',
                'answer': final_result['final_answer'],
                'sources': final_result.get('sources', []),
                'iterations': final_result.get('iteration_count', 0)
            }
            yield f"data: {json.dumps(final_data)}\n\n"

        except Exception as e:
            logger.error("❌ Error during streaming research: %s", str(e), exc_info=True)
            error_data = {'event': 'error', 'message': str(e)}
            yield f"data: {json.dumps(error_data)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )
