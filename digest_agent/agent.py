from __future__ import annotations
from langgraph.graph import StateGraph, END
from .utils.state import DigestState
from .utils.nodes import fetch_node, clean_node
# , rank_node, summarize_node, email_node

def build_graph():
    graph = StateGraph(DigestState)
    graph.add_node("fetch", fetch_node)
    graph.add_node("clean", clean_node)
    # graph.add_node("rank", rank_node)
    # graph.add_node("summarize", summarize_node)
    # graph.add_node("email", email_node)

    graph.set_entry_point("fetch")
    graph.add_edge("fetch", "clean")
    graph.add_edge("clean", END)
    # graph.add_edge("clean", "rank")
    # graph.add_edge("rank", "summarize")
    # graph.add_edge("summarize", "email")
    # graph.add_edge("email", END)

    return graph.compile()