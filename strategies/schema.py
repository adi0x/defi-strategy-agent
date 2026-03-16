from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Strategy:
    id: str
    description: str          # human-readable e.g. "Supply USDC when APY > 4%"
    asset: str                # e.g. "USDC", "ETH", "WBTC"
    action: str               # "supply" | "borrow"
    apy_threshold: float      # enter when APY crosses this
    exit_apy: float           # exit when APY drops below this
    min_liquidity_usd: float  # only enter if pool liquidity > this
    max_utilization: float    # only enter if utilization < this (risk control)
    score: Optional[float] = None
    backtest_return: Optional[float] = None
    backtest_sharpe: Optional[float] = None
    generation: int = 0       # how many mutations deep
    parent_id: Optional[str] = None

@dataclass 
class AgentState:
    strategies_tested: list = field(default_factory=list)
    winners: list = field(default_factory=list)
    current_strategy: Optional[Strategy] = None
    iteration: int = 0
    max_winners: int = 5
    status: str = "running"   # "running" | "done"
    logs: list = field(default_factory=list)
