"""Visualize the LangGraph Research Agent workflow."""
from research_agent import create_research_graph


def print_graph_structure():
    """Print a detailed visualization of the graph structure."""

    print("=" * 80)
    print("RESEARCH AGENT - LangGraph State & Node Structure")
    print("=" * 80)

    # State Structure
    print("\n📊 STATE STRUCTURE (ResearchState)")
    print("-" * 80)
    print("""
┌─────────────────────────────────────────────────────────────────────────┐
│                           ResearchState                                  │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  INPUT:                                                                  │
│    • question: str                    # The research question           │
│                                                                          │
│  PLANNING:                                                               │
│    • research_plan: List[str]         # 2-3 search queries              │
│                                                                          │
│  SEARCH RESULTS:                                                         │
│    • search_results: List[dict]       # Accumulated web search results  │
│      (Annotated with 'add' operator - results accumulate across runs)   │
│                                                                          │
│  ANALYSIS:                                                               │
│    • has_enough_info: bool            # Decision flag                   │
│    • iteration_count: int             # Tracks iterations (max 2)       │
│                                                                          │
│  OUTPUT:                                                                 │
│    • final_answer: str                # Synthesized comprehensive answer│
│    • sources: List[str]               # URLs of all sources used        │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
    """)

    # Graph Flow
    print("\n🔄 GRAPH FLOW DIAGRAM")
    print("-" * 80)
    print("""
                                ┌─────────┐
                                │  START  │
                                └────┬────┘
                                     │
                                     ▼
                            ┌────────────────┐
                            │  1. PLAN       │
                            │  plan_research │
                            └────────┬───────┘
                                     │
                         Creates 2-3 search queries
                                     │
                                     ▼
                            ┌────────────────┐
                    ┌──────▶│  2. SEARCH     │
                    │       │  search_web    │
                    │       └────────┬───────┘
                    │                │
                    │    Executes web searches via Tavily
                    │                │
                    │                ▼
                    │       ┌────────────────┐
                    │       │  3. ANALYZE    │
                    │       │  analyze_results│
                    │       └────────┬───────┘
                    │                │
                    │    Checks: has_enough_info?
                    │                │
                    │                ▼
                    │         ┌─────────────┐
                    │         │ CONDITIONAL │
                    │         │should_continue
                    │         └──┬───────┬──┘
                    │            │       │
                    │      needs more    enough info
                    │            │       │
                    └────────────┘       ▼
                                  ┌──────────────┐
                                  │  4. GENERATE │
                                  │generate_answer
                                  └──────┬───────┘
                                         │
                            Synthesizes final answer
                                         │
                                         ▼
                                    ┌────────┐
                                    │  END   │
                                    └────────┘
    """)

    # Node Details
    print("\n⚙️  NODE DETAILS")
    print("-" * 80)
    print("""
1. PLAN NODE (plan_research)
   ├─ Input:  question
   ├─ Action: Uses OpenAI to generate 2-3 targeted search queries
   ├─ Output: Updates research_plan
   └─ Next:   → SEARCH

2. SEARCH NODE (search_web)
   ├─ Input:  research_plan (list of queries)
   ├─ Action: Executes Tavily web searches for each query
   │          Returns top 3 results per query (configurable)
   ├─ Output: Updates search_results (accumulated via 'add' operator)
   └─ Next:   → ANALYZE

3. ANALYZE NODE (analyze_results)
   ├─ Input:  search_results, iteration_count
   ├─ Action: Determines if enough information gathered
   │          Checks: results exist AND iteration < max_iterations
   ├─ Output: Updates has_enough_info, iteration_count
   └─ Next:   → CONDITIONAL (should_continue)

4. CONDITIONAL (should_continue)
   ├─ Input:  has_enough_info
   ├─ Logic:  if has_enough_info → "generate"
   │          else → "search" (loop back)
   └─ Routes: → SEARCH (loop) OR → GENERATE (continue)

5. GENERATE NODE (generate_answer)
   ├─ Input:  question, search_results
   ├─ Action: Uses OpenAI to synthesize comprehensive answer
   │          Combines info from all search results
   │          Includes citations
   ├─ Output: Updates final_answer, sources
   └─ Next:   → END
    """)

    # State Transitions
    print("\n📈 STATE TRANSITION EXAMPLE")
    print("-" * 80)
    print("""
Initial State:
  {
    "question": "What are the latest AI trends?",
    "research_plan": [],
    "search_results": [],
    "has_enough_info": False,
    "iteration_count": 0,
    "final_answer": "",
    "sources": []
  }

After PLAN:
  {
    "question": "What are the latest AI trends?",
    "research_plan": [
      "latest AI trends 2024",
      "emerging AI technologies 2024",
      "AI industry developments"
    ],
    "search_results": [],
    ...
  }

After SEARCH (1st iteration):
  {
    ...
    "search_results": [
      {"title": "...", "content": "...", "url": "..."},
      {"title": "...", "content": "...", "url": "..."},
      ... (9 results total, 3 per query)
    ],
    ...
  }

After ANALYZE:
  {
    ...
    "has_enough_info": True,
    "iteration_count": 1,
    ...
  }

After GENERATE:
  {
    ...
    "final_answer": "Based on recent developments...",
    "sources": ["https://...", "https://...", ...]
  }
    """)

    print("\n" + "=" * 80)
    print("Graph successfully compiled and ready to use!")
    print("=" * 80)


def visualize_with_mermaid():
    """Generate Mermaid diagram code."""
    print("\n\n🎨 MERMAID DIAGRAM CODE (paste in https://mermaid.live)")
    print("-" * 80)
    print("""
graph TD
    A[START] --> B[Plan Research]
    B --> C[Search Web]
    C --> D[Analyze Results]
    D --> E{Has Enough Info?}
    E -->|No - Need More| C
    E -->|Yes| F[Generate Answer]
    F --> G[END]

    style A fill:#667eea,stroke:#333,stroke-width:2px,color:#fff
    style B fill:#48bb78,stroke:#333,stroke-width:2px,color:#fff
    style C fill:#4299e1,stroke:#333,stroke-width:2px,color:#fff
    style D fill:#ed8936,stroke:#333,stroke-width:2px,color:#fff
    style E fill:#f56565,stroke:#333,stroke-width:2px,color:#fff
    style F fill:#9f7aea,stroke:#333,stroke-width:2px,color:#fff
    style G fill:#667eea,stroke:#333,stroke-width:2px,color:#fff
    """)


if __name__ == "__main__":
    # Print detailed structure
    print_graph_structure()

    # Generate Mermaid code
    visualize_with_mermaid()

    # Create the actual graph
    print("\n\n🔧 Creating actual LangGraph instance...")
    graph = create_research_graph()
    print("✅ Graph created successfully!")

    # Try to get graph representation
    try:
        print("\n📋 LangGraph Internal Structure:")
        print(f"Graph type: {type(graph)}")
        print(f"Graph nodes: {list(graph.nodes.keys()) if hasattr(graph, 'nodes') else 'N/A'}")
    except Exception as e:
        print(f"Note: Could not introspect graph internals: {e}")
