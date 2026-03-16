from langgraph.graph import StateGraph, END
from agents.generator import generate_strategy
from agents.backtester import backtest_strategy
from agents.evaluator import evaluate_strategy, should_continue
from agents.mutator import mutate_strategy
from typing import TypedDict, Any

class GraphState(TypedDict):
    current_strategy: Any
    strategies_tested: list
    winners: list
    iteration: int
    max_winners: int
    last_verdict: str
    logs: list

def build_graph():
    graph = StateGraph(GraphState)

    # Add nodes
    graph.add_node("generate", generate_strategy)
    graph.add_node("backtest", backtest_strategy)
    graph.add_node("evaluate", evaluate_strategy)
    graph.add_node("mutate", mutate_strategy)

    # Entry point
    graph.set_entry_point("generate")

    # Linear edges
    graph.add_edge("generate", "backtest")
    graph.add_edge("backtest", "evaluate")
    graph.add_edge("mutate", "backtest")

    # Conditional edge after evaluation
    graph.add_conditional_edges(
        "evaluate",
        should_continue,
        {
            "generate": "generate",
            "mutate": "mutate",
            "done": END
        }
    )

    return graph.compile()
