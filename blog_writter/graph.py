from langgraph.graph import END, START, StateGraph

from blog_writter.nodes import (
    analyze_topic,
    assemble_blog,
    create_outline,
    research_sections,
    save_blog,
    write_sections,
)
from blog_writter.state import BlogState

# ---------------------------------------------------------------------------
# Build the workflow graph
# ---------------------------------------------------------------------------
workflow = StateGraph(BlogState)

workflow.add_node("analyze_topic", analyze_topic)
workflow.add_node("create_outline", create_outline)
workflow.add_node("research_sections", research_sections)
workflow.add_node("write_sections", write_sections)
workflow.add_node("assemble_blog", assemble_blog)
workflow.add_node("save_blog", save_blog)

# Linear pipeline: each step feeds into the next
workflow.add_edge(START, "analyze_topic")
workflow.add_edge("analyze_topic", "create_outline")
workflow.add_edge("create_outline", "research_sections")
workflow.add_edge("research_sections", "write_sections")
workflow.add_edge("write_sections", "assemble_blog")
workflow.add_edge("assemble_blog", "save_blog")
workflow.add_edge("save_blog", END)

blog_graph = workflow.compile()
