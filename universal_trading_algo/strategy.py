"""Default trading strategy implementation."""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from .config import StrategyConfig
from .data import Bar
from .indicators import atr, ema, rsi

class Signal(str, Enum):
    BUY = "buy"; SELL = "sell"; HOLD = "hold"

@dataclass(frozen=True)
class TradingStrategy:
    config: StrategyConfig = StrategyConfig()
    def generate_signals(self, bars: list[Bar]) -> list[dict[str, float | str | None]]:
        self.config.validate()
        closes = [bar["close"] for bar in bars]
        fast = ema(closes, self.config.fast_window); slow = ema(closes, self.config.slow_window)
        momentum = rsi(closes, self.config.rsi_window); volatility = atr(bars, self.config.atr_window)
        rows: list[dict[str, float | str | None]] = []
        for index, bar in enumerate(bars):
            signal = Signal.HOLD.value
            if index and None not in (fast[index-1], slow[index-1], fast[index], slow[index], momentum[index]):
                crossed_up = fast[index-1] <= slow[index-1] and fast[index] > slow[index]  # type: ignore[operator]
                crossed_down = fast[index-1] >= slow[index-1] and fast[index] < slow[index]  # type: ignore[operator]
                if crossed_up and momentum[index] >= self.config.rsi_buy_threshold: signal = Signal.BUY.value  # type: ignore[operator]
                elif crossed_down or momentum[index] <= self.config.rsi_sell_threshold: signal = Signal.SELL.value  # type: ignore[operator]
            rows.append({**bar, "fast_ema": fast[index], "slow_ema": slow[index], "rsi": momentum[index], "atr": volatility[index], "signal": signal})
        return rows
