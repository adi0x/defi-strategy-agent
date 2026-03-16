from data.aave_fetcher import get_historical_apy

def backtest_strategy(state: dict) -> dict:
    strategy = state["current_strategy"]
    history = get_historical_apy(strategy["asset"], days=30)

    if not history:
        return {**state, "current_strategy": {**strategy, "backtest_return": 0, "backtest_sharpe": 0, "time_in_market": 0}}

    in_position = False
    daily_returns = []
    position_hours = 0

    for point in history:
        apy = point["supplyAPY"]
        utilization = point["utilization"]
        liquidity = point["liquidityUSD"]

        entry_ok = (
            apy >= strategy["apy_threshold"] and
            utilization <= strategy["max_utilization"] and
            liquidity >= strategy["min_liquidity_usd"]
        )
        exit_triggered = apy < strategy["exit_apy"]

        if not in_position and entry_ok:
            in_position = True
        if in_position and exit_triggered:
            in_position = False

        if in_position:
            hourly_return = apy / 365 / 24  # APY to hourly
            daily_returns.append(hourly_return)
            position_hours += 1

    if not daily_returns:
        return {**state, "current_strategy": {**strategy, "backtest_return": 0, "backtest_sharpe": 0, "time_in_market": 0}}

    import statistics
    total_return = sum(daily_returns) * 100
    avg = statistics.mean(daily_returns)
    std = statistics.stdev(daily_returns) if len(daily_returns) > 1 else 0.0001
    sharpe = (avg / std) * (8760 ** 0.5)  # annualized
    time_in_market = position_hours / len(history)

    log = f"  Backtest: return={total_return:.4f}%, sharpe={sharpe:.2f}, time_in_market={time_in_market:.0%}"
    print(log)

    return {
        **state,
        "current_strategy": {
            **strategy,
            "backtest_return": round(total_return, 6),
            "backtest_sharpe": round(sharpe, 4),
            "time_in_market": round(time_in_market, 4),
        },
        "logs": state.get("logs", []) + [log]
    }
