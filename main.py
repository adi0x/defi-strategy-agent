import json
from graph import build_graph
from dotenv import load_dotenv

load_dotenv()

def main():
    print("=" * 50)
    print("  DeFi Strategy Agent — Aave V3 Base")
    print("  Looking for 5 winning yield strategies...")
    print("=" * 50)

    graph = build_graph()

    initial_state = {
        "current_strategy": None,
        "strategies_tested": [],
        "winners": [],
        "iteration": 0,
        "max_winners": 5,
        "last_verdict": "",
        "logs": []
    }

    final_state = graph.invoke(initial_state)

    print("\n" + "=" * 50)
    print(f"  Done! Found {len(final_state['winners'])} winning strategies")
    print(f"  Total tested: {len(final_state['strategies_tested'])}")
    print("=" * 50)

    print("\n WINNING STRATEGIES:")
    for i, w in enumerate(final_state["winners"], 1):
        print(f"\n{i}. {w['description']}")
        print(f"   Asset: {w['asset']} | APY threshold: {w['apy_threshold']}%")
        print(f"   Score: {w['score']:.2f} | Return: {w['backtest_return']:.2f}% | Sharpe: {w['backtest_sharpe']:.2f}")

    # Save results
    with open("results.json", "w") as f:
        json.dump({
            "winners": final_state["winners"],
            "total_tested": len(final_state["strategies_tested"]),
            "iterations": final_state["iteration"]
        }, f, indent=2)

    print("\n Results saved to results.json")

if __name__ == "__main__":
    main()
