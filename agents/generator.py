import anthropic
import json
import uuid
from strategies.schema import Strategy
from data.aave_fetcher import get_aave_reserves

client = anthropic.Anthropic()

def generate_strategy(state: dict) -> dict:
    """LangGraph node: generate a new yield strategy using Claude."""
    
    reserves = get_aave_reserves()
    winners_so_far = state.get("winners", [])
    iteration = state.get("iteration", 0)

    # Build context about what's already been tried
    tried = [s["description"] for s in state.get("strategies_tested", [])]
    tried_str = "\n".join(f"- {t}" for t in tried[-5:]) if tried else "None yet"

    winners_str = "\n".join(
        f"- {w['description']} (score: {w['score']:.2f})" 
        for w in winners_so_far
    ) if winners_so_far else "None yet"

    reserves_str = "\n".join(
        f"- {r['symbol']}: supplyAPY={r['supplyAPY']:.1f}%, utilization={r['utilization']:.0%}, liquidityUSD=${r['liquidityUSD']/1e6:.1f}M"
        for r in reserves
    )

    prompt = f"""You are a DeFi yield strategy generator for Aave V3 on Base.

Current Aave V3 Base market conditions:
{reserves_str}

Strategies already tried:
{tried_str}

Winning strategies so far:
{winners_str}

Generate ONE new yield strategy that hasn't been tried. Be specific with numbers.

Respond ONLY with a JSON object, no markdown:
{{
  "description": "human readable strategy description",
  "asset": "USDC|ETH|WBTC|USDT|cbETH",
  "action": "supply",
  "apy_threshold": <float: enter when APY is above this %>,
  "exit_apy": <float: exit when APY drops below this %>,
  "min_liquidity_usd": <float: minimum pool liquidity in USD>,
  "max_utilization": <float: 0-1, max utilization ratio to enter>
}}"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()
    data = json.loads(raw)

    strategy = Strategy(
        id=str(uuid.uuid4())[:8],
        description=data["description"],
        asset=data["asset"],
        action=data["action"],
        apy_threshold=float(data["apy_threshold"]),
        exit_apy=float(data["exit_apy"]),
        min_liquidity_usd=float(data["min_liquidity_usd"]),
        max_utilization=float(data["max_utilization"]),
        generation=state.get("current_generation", 0)
    )

    log = f"[Iter {iteration}] Generated: {strategy.description}"
    print(log)

    return {
        **state,
        "current_strategy": strategy.__dict__,
        "iteration": iteration + 1,
        "logs": state.get("logs", []) + [log]
    }
