"""Generate a visual image of the LangGraph."""
from research_agent import create_research_graph
from IPython.display import Image, display


def generate_graph_image():
    """Generate and save graph visualization as PNG."""
    print("🎨 Generating graph visualization...")

    # Create the graph
    graph = create_research_graph()

    try:
        # Try to get the mermaid PNG
        png_data = graph.get_graph().draw_mermaid_png()

        # Save to file
        output_file = "research_agent_graph.png"
        with open(output_file, "wb") as f:
            f.write(png_data)

        print(f"✅ Graph visualization saved to: {output_file}")
        print(f"📂 Open the file to see the visual graph!")

        return output_file

    except Exception as e:
        print(f"❌ Could not generate PNG: {e}")
        print("\n💡 Alternative: Use the Mermaid code from visualize_graph.py")
        print("   Paste it into https://mermaid.live to see the visual diagram")
        return None


if __name__ == "__main__":
    generate_graph_image()
