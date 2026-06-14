"""The LangGraph definition. This is where the nodes are wired into a sequence:

    prepare -> transcribe -> chunk -> extract_code -> explain -> quiz -> assemble

A 'StateGraph' is just nodes (functions) connected by edges. The state dict flows
through; each node returns the keys it wants to merge in. Because LangSmith tracing
is on, every node shows up as a step you can inspect in the LangSmith UI."""
from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes.assemble import assemble
from .nodes.chunk import chunk
from .nodes.explain import explain
from .nodes.extract_code import extract_code
from .nodes.prepare import prepare
from .nodes.quiz import quiz
from .nodes.synthesize_code import synthesize_code
from .nodes.transcribe import transcribe
from .state import PipelineState


def build_graph():
    g = StateGraph(PipelineState)

    g.add_node("prepare", prepare)
    g.add_node("transcribe", transcribe)
    g.add_node("chunk", chunk)
    g.add_node("extract_code", extract_code)
    g.add_node("explain", explain)
    g.add_node("synthesize_code", synthesize_code)
    g.add_node("quiz", quiz)
    g.add_node("assemble", assemble)

    g.add_edge(START, "prepare")
    g.add_edge("prepare", "transcribe")
    g.add_edge("transcribe", "chunk")
    g.add_edge("chunk", "extract_code")
    g.add_edge("extract_code", "explain")
    g.add_edge("explain", "synthesize_code")
    g.add_edge("synthesize_code", "quiz")
    g.add_edge("quiz", "assemble")
    g.add_edge("assemble", END)

    return g.compile()


# Compiled once and reused.
graph = build_graph()
