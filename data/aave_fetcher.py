import requests
import os
from datetime import datetime, timedelta

# Aave V3 Base subgraph
SUBGRAPH_URL = "https://gateway.thegraph.com/api/{api_key}/subgraphs/id/GQFbb95cE6d8mV989mL5figjaGaKCQB3xqYrr1bRyXqF"

def get_aave_reserves() -> list[dict]:
    """Fetch current reserve data from Aave V3 on Base."""
    query = """
    {
      reserves(where: {isActive: true}) {
        symbol
        name
        liquidityRate
        variableBorrowRate
        utilizationRate
        totalLiquidity
        totalCurrentVariableDebt
        price {
          priceInEth
        }
      }
    }
    """
    api_key = os.getenv("GRAPH_API_KEY", "")
    url = SUBGRAPH_URL.format(api_key=api_key)
    
    try:
        resp = requests.post(url, json={"query": query}, timeout=10)
        data = resp.json()
        reserves = data.get("data", {}).get("reserves", [])
        
        # Convert ray units (1e27) to percentages
        for r in reserves:
            r["supplyAPY"] = float(r["liquidityRate"]) / 1e27 * 100
            r["borrowAPY"] = float(r["variableBorrowRate"]) / 1e27 * 100
            r["utilization"] = float(r["utilizationRate"]) / 1e27
            r["liquidityUSD"] = float(r["totalLiquidity"]) / 1e6  # rough USD
        
        return reserves
    except Exception as e:
        print(f"Subgraph error: {e}")
        return _get_mock_reserves()

def get_historical_apy(asset: str, days: int = 30) -> list[dict]:
    """Fetch historical APY data for backtesting."""
    query = """
    query($asset: String!, $since: Int!) {
      reserveParamsHistoryItems(
        where: {
          reserve_contains: $asset,
          timestamp_gte: $since
        }
        orderBy: timestamp
        orderDirection: asc
        first: 1000
      ) {
        timestamp
        liquidityRate
        variableBorrowRate
        utilizationRate
        totalLiquidity
      }
    }
    """
    since = int((datetime.now() - timedelta(days=days)).timestamp())
    api_key = os.getenv("GRAPH_API_KEY", "")
    url = SUBGRAPH_URL.format(api_key=api_key)

    try:
        resp = requests.post(
            url,
            json={"query": query, "variables": {"asset": asset.lower(), "since": since}},
            timeout=10
        )
        data = resp.json()
        items = data.get("data", {}).get("reserveParamsHistoryItems", [])

        history = []
        for item in items:
            history.append({
                "timestamp": item["timestamp"],
                "supplyAPY": float(item["liquidityRate"]) / 1e27 * 100,
                "borrowAPY": float(item["variableBorrowRate"]) / 1e27 * 100,
                "utilization": float(item["utilizationRate"]) / 1e27,
                "liquidityUSD": float(item["totalLiquidity"]) / 1e6,
            })
        return history
    except Exception as e:
        print(f"Historical fetch error: {e}")
        return _get_mock_history(days)

def _get_mock_reserves() -> list[dict]:
    """Mock data for testing without API key."""
    return [
        {"symbol": "USDC", "supplyAPY": 4.2, "borrowAPY": 6.1, "utilization": 0.72, "liquidityUSD": 45000000},
        {"symbol": "ETH",  "supplyAPY": 2.1, "borrowAPY": 3.8, "utilization": 0.58, "liquidityUSD": 120000000},
        {"symbol": "WBTC", "supplyAPY": 1.8, "borrowAPY": 3.2, "utilization": 0.51, "liquidityUSD": 30000000},
        {"symbol": "USDT", "supplyAPY": 3.9, "borrowAPY": 5.8, "utilization": 0.68, "liquidityUSD": 25000000},
        {"symbol": "cbETH","supplyAPY": 2.4, "borrowAPY": 4.1, "utilization": 0.61, "liquidityUSD": 18000000},
    ]

def _get_mock_history(days: int) -> list[dict]:
    """Mock historical data for backtesting."""
    import random
    history = []
    base_apy = 4.0
    for i in range(days * 24):  # hourly data points
        base_apy += random.uniform(-0.1, 0.1)
        base_apy = max(1.0, min(8.0, base_apy))
        history.append({
            "timestamp": int((datetime.now() - timedelta(hours=days*24-i)).timestamp()),
            "supplyAPY": round(base_apy, 2),
            "borrowAPY": round(base_apy * 1.5, 2),
            "utilization": round(random.uniform(0.5, 0.85), 2),
            "liquidityUSD": random.uniform(20000000, 60000000),
        })
    return history
