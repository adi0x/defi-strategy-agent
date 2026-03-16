import anthropic
import json
import uuid

client = anthropic.Anthropic()

def mutate_strategy(state: dict) -> dict:
    """LangGraph node: mutate a winning strategy to find better variations."""

    strategy = state["current_strategy"]

    prompt = f"""You are a DeFi strategy optimizer.

This strategy scored {strategy['score']:.2f}/1.0 with {strategy['backtest_return']:.2f}% return and {strategy['backtest_sharpe']:.2f} sharpe:

"{strategy['description']}"
- asset: {strategy['asset']}
- apy_threshold: {strategy['apy_threshold']}
- exit_apy: {strategy['exit_apy']}
- min_liquidity_usd: {strategy['min_liquidity_usd']}
- max_utilization: {strategy['max_utilization']}

Generate ONE mutated variation — change 1-2 parameters slightly to try to improve it.

Respond ONLY with a JSON object, no markdown:
{{
  "description": "description of mutated strategy",
  "asset": "same or different asset",
  "action": "supply",
  "apy_threshold": <float>,
  "exit_apy": <float>,
  "min_liquidity_usd": <float>,
  "max_utilization": <float>
}}"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    data = json.loads(raw)

    mutated = {
        "id": str(uuid.uuid4())[:8],
        "description": data["description"],
        "asset": data["asset"],
        "action": data["action"],
        "apy_threshold": float(data["apy_threshold"]),
        "exit_apy": float(data["exit_apy"]),
        "min_liquidity_usd": float(data["min_liquidity_usd"]),
        "max_utilization": float(data["max_utilization"]),
        "generation": strategy.get("generation", 0) + 1,
        "parent_id": strategy["id"],
        "score": None,
        "backtest_return": None,
        "backtest_sharpe": None,
    }

    log = f"  Mutated → {mutated['description']}"
    print(log)

    return {
        **state,
        "current_strategy": mutated,
        "logs": state.get("logs", []) + [log]
    }
