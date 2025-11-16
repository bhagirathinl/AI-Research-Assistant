"""Simple test client for the Research Agent API."""
import requests
import json


def test_research_api(question: str, base_url: str = "http://localhost:8000"):
    """Test the research API with a question."""

    print(f"\n{'='*60}")
    print(f"Testing Research Agent")
    print(f"{'='*60}\n")
    print(f"Question: {question}\n")

    # Test health endpoint
    print("Checking API health...")
    health_response = requests.get(f"{base_url}/health")
    if health_response.status_code == 200:
        print("✅ API is healthy\n")
    else:
        print("❌ API health check failed")
        return

    # Make research request
    print("Sending research request...\n")
    response = requests.post(
        f"{base_url}/research",
        json={"question": question},
        timeout=120  # 2 minute timeout
    )

    if response.status_code == 200:
        result = response.json()

        print(f"{'='*60}")
        print(f"RESULTS")
        print(f"{'='*60}\n")

        print(f"Answer:\n{result['answer']}\n")

        print(f"\nSources ({len(result['sources'])}):")
        for i, source in enumerate(result['sources'], 1):
            print(f"  {i}. {source}")

        print(f"\nIterations: {result['iterations']}")
        print(f"\n{'='*60}\n")

    else:
        print(f"❌ Request failed with status {response.status_code}")
        print(f"Error: {response.text}")


if __name__ == "__main__":
    # Example questions to test
    questions = [
        "What are the latest developments in quantum computing in 2024?",
        "Explain how LangGraph works for building AI agents",
        "What is the difference between RAG and fine-tuning in LLMs?"
    ]

    # Test with the first question
    test_research_api(questions[0])

    # Uncomment to test more questions
    # for q in questions[1:]:
    #     test_research_api(q)
