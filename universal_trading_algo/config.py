"""Configuration models for the trading algorithm."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StrategyConfig:
    """Parameters used by the default trend/momentum strategy."""

    fast_window: int = 10
    slow_window: int = 30
    rsi_window: int = 14
    rsi_buy_threshold: float = 55.0
    rsi_sell_threshold: float = 45.0
    atr_window: int = 14

    def validate(self) -> None:
        if self.fast_window <= 0:
            raise ValueError("fast_window must be positive")
        if self.slow_window <= self.fast_window:
            raise ValueError("slow_window must be greater than fast_window")
        if self.rsi_window <= 0 or self.atr_window <= 0:
            raise ValueError("indicator windows must be positive")
        if not 0 <= self.rsi_sell_threshold <= self.rsi_buy_threshold <= 100:
            raise ValueError("RSI thresholds must be ordered between 0 and 100")


@dataclass(frozen=True)
class RiskConfig:
    """Risk-management parameters used during backtests."""

    starting_cash: float = 10_000.0
    risk_per_trade: float = 0.01
    max_position_fraction: float = 0.25
    atr_stop_multiple: float = 2.0
    reward_to_risk: float = 2.0
    commission_rate: float = 0.0005

    def validate(self) -> None:
        if self.starting_cash <= 0:
            raise ValueError("starting_cash must be positive")
        if not 0 < self.risk_per_trade <= 1:
            raise ValueError("risk_per_trade must be in (0, 1]")
        if not 0 < self.max_position_fraction <= 1:
            raise ValueError("max_position_fraction must be in (0, 1]")
        if self.atr_stop_multiple <= 0 or self.reward_to_risk <= 0:
            raise ValueError("stop and reward multiples must be positive")
        if self.commission_rate < 0:
            raise ValueError("commission_rate cannot be negative")


@dataclass(frozen=True)
class AlgoConfig:
    """Top-level configuration object."""

    strategy: StrategyConfig = StrategyConfig()
    risk: RiskConfig = RiskConfig()

    def validate(self) -> None:
        self.strategy.validate()
        self.risk.validate()
