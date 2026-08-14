"""Universal Trading Algo package."""

from .backtester import BacktestResult, Backtester
from .config import AlgoConfig, RiskConfig, StrategyConfig
from .strategy import Signal, TradingStrategy

__all__ = [
    "AlgoConfig",
    "BacktestResult",
    "Backtester",
    "RiskConfig",
    "Signal",
    "StrategyConfig",
    "TradingStrategy",
]
