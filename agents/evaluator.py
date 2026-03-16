def evaluate_strategy(state: dict) -> dict:
    strategy = state["current_strategy"]

    time_in_market = strategy.get("time_in_market", 0)
    sharpe = strategy.get("backtest_sharpe", 0)
    apy_threshold = strategy.get("apy_threshold", 0)

    # Score based on what we know works: time in market + reasonable threshold
    activity_score = min(time_in_market * 1.2, 1.0)
    sharpe_score = min(max(sharpe / 50.0, 0), 1.0)  # sharpe is huge due to low std
    threshold_score = 1.0 if apy_threshold <= 4.0 else 0.3  # reward realistic thresholds

    score = (activity_score * 0.5) + (sharpe_score * 0.3) + (threshold_score * 0.2)
    score = round(score, 4)

    verdict = "KEEP" if score >= 0.15 else "DISCARD"
    log = f"  Score: {score:.2f} → {verdict}"
    print(log)

    updated_strategy = {**strategy, "score": score}
    strategies_tested = state.get("strategies_tested", []) + [updated_strategy]
    winners = state.get("winners", [])
    if verdict == "KEEP":
        winners = winners + [updated_strategy]

    return {
        **state,
        "current_strategy": updated_strategy,
        "strategies_tested": strategies_tested,
        "winners": winners,
        "last_verdict": verdict,
        "logs": state.get("logs", []) + [log]
    }

def should_continue(state: dict) -> str:
    winners = state.get("winners", [])
    iteration = state.get("iteration", 0)
    if len(winners) >= state.get("max_winners", 5):
        return "done"
    if iteration >= 20:
        return "done"
    return "mutate" if state.get("last_verdict") == "KEEP" else "generate"
