# Multi-Step Research Agent

A production-ready research assistant powered by **LangGraph**, **OpenAI**, and **Tavily Search API**. This application uses a multi-step workflow to answer complex research questions by planning searches, gathering information from the web, and synthesizing comprehensive answers.

## Features

- **Intelligent Research Planning**: Automatically breaks down questions into targeted search queries
- **Web Search Integration**: Uses Tavily API for high-quality, AI-optimized search results
- **Iterative Information Gathering**: Can perform multiple search iterations for complex questions
- **FastAPI REST API**: Production-ready API with streaming support
- **LangGraph Orchestration**: Sophisticated workflow with conditional logic and state management
- **Structured Logging**: Comprehensive logging for debugging and monitoring
- **Configuration Management**: Environment-based configuration with validation

## Architecture

The research workflow follows this graph structure:

```
START → Plan Research → Search Web → Analyze Results → [Decision Point]
                           ↑                              ↓
                           └──── (needs more info) ──────┘
                                                          ↓
                                                   Generate Answer → END
```

### Workflow Nodes

1. **Plan Research**: Analyzes the question and creates 2-3 targeted search queries
2. **Search Web**: Executes searches using Tavily API
3. **Analyze Results**: Determines if enough information has been gathered
4. **Generate Answer**: Synthesizes a comprehensive answer from all search results

## Project Structure

```
helloworld/
├── research_agent/          # Core research agent logic
│   ├── __init__.py
│   ├── state.py            # State definitions
│   ├── nodes.py            # Workflow node functions
│   └── graph.py            # LangGraph workflow
├── api/                     # FastAPI application
│   ├── __init__.py
│   └── main.py             # API endpoints
├── static/                  # Web UI
│   └── index.html          # Single-page application
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── test_client.py          # Test script for API
├── .env.example           # Environment variables template
├── .gitignore             # Git ignore rules
└── README.md              # This file
```

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Tavily API key ([Get one here](https://tavily.com))

### Installation

1. **Clone or navigate to the project directory**

```bash
cd /Users/bhagirathi/projects/git-apps/Langraph/helloworld
```

2. **Create a virtual environment**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=sk-your-actual-openai-key
TAVILY_API_KEY=tvly-your-actual-tavily-key
```

## Running the Application

### Start the Application

```bash
python -m api.main
```

Or using uvicorn directly:

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Access the Application

- **Web UI**: `http://localhost:8000` (Beautiful web interface)
- **API Documentation**: `http://localhost:8000/docs` (Swagger UI)
- **Health Check**: `http://localhost:8000/health`

The web UI provides:
- Clean, modern interface with real-time streaming
- Example questions to get started
- Source citations with clickable links
- Mobile-responsive design

### API Endpoints

#### 1. Health Check

```bash
curl http://localhost:8000/health
```

#### 2. Research Query (Standard)

```bash
curl -X POST http://localhost:8000/research \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the latest developments in quantum computing in 2024?"
  }'
```

Response:
```json
{
  "question": "What are the latest developments in quantum computing in 2024?",
  "answer": "Based on recent developments...",
  "sources": [
    "https://example.com/article1",
    "https://example.com/article2"
  ],
  "iterations": 1
}
```

#### 3. Research Query (Streaming)

```bash
curl -X POST http://localhost:8000/research/stream \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Explain the impact of AI on healthcare"
  }'
```

Returns Server-Sent Events (SSE) stream with progress updates.

## Configuration Options

Edit `.env` file to customize:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `TAVILY_API_KEY` | Tavily Search API key | Required |
| `OPENAI_MODEL` | OpenAI model to use | `gpt-4o-mini` |
| `MAX_SEARCH_RESULTS` | Results per search query | `3` |
| `MAX_ITERATIONS` | Max research iterations | `2` |
| `API_HOST` | API server host | `0.0.0.0` |
| `API_PORT` | API server port | `8000` |
| `LOG_LEVEL` | Logging level | `INFO` |

## Example Usage (Python)

```python
import requests

# Make a research request
response = requests.post(
    "http://localhost:8000/research",
    json={"question": "What are the benefits of LangGraph for building AI agents?"}
)

result = response.json()
print(f"Answer: {result['answer']}")
print(f"Sources: {result['sources']}")
```

## Production Deployment

### Using Docker (Recommended)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t research-agent .
docker run -p 8000:8000 --env-file .env research-agent
```

### Environment Variables in Production

For production deployments:
- Store API keys in secure environment variable management (AWS Secrets Manager, Azure Key Vault, etc.)
- Set `API_RELOAD=False`
- Use `LOG_LEVEL=WARNING` or `ERROR`
- Configure CORS origins in `api/main.py`

### Scaling Considerations

- Use a process manager like Gunicorn with multiple workers
- Consider caching search results (Redis)
- Implement rate limiting
- Monitor API usage and costs

## Development

### Running in Development Mode

```bash
uvicorn api.main:app --reload --log-level debug
```

### Testing the Workflow

You can test individual components:

```python
from research_agent import create_research_graph

# Create and test the graph
graph = create_research_graph()

result = graph.invoke({
    "question": "What is LangGraph?",
    "research_plan": [],
    "search_results": [],
    "has_enough_info": False,
    "iteration_count": 0,
    "final_answer": "",
    "sources": []
})

print(result["final_answer"])
```

## Troubleshooting

**Issue**: `pydantic.errors.PydanticUserError: Field required`
- **Solution**: Make sure your `.env` file contains all required API keys

**Issue**: Import errors
- **Solution**: Ensure you're running from the project root directory and virtual environment is activated

**Issue**: Tavily API errors
- **Solution**: Verify your Tavily API key is valid and you haven't exceeded rate limits

**Issue**: OpenAI rate limits
- **Solution**: Consider using GPT-3.5-turbo instead of GPT-4, or implement retry logic

## Cost Optimization

- Use `gpt-4o-mini` (cheaper) instead of `gpt-4` for most queries
- Reduce `MAX_SEARCH_RESULTS` to lower Tavily API costs
- Implement caching for repeated questions
- Set appropriate `MAX_ITERATIONS` to prevent excessive API calls

## License

MIT License - feel free to use this project for any purpose.

## Contributing

Contributions welcome! Areas for improvement:
- Add support for document-based RAG
- Implement caching layer
- Add more sophisticated result analysis
- Support for multiple search providers
- Add authentication/authorization
- Create a web UI

## Support

For issues or questions:
1. Check the API documentation at `/docs`
2. Review logs with `LOG_LEVEL=DEBUG`
3. Verify API keys are correctly set

---

Built with LangGraph, OpenAI, and Tavily
