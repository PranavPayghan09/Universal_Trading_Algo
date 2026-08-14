"""Backtesting engine for generated trading signals."""
from __future__ import annotations
from dataclasses import dataclass
from .config import AlgoConfig
from .data import Bar
from .strategy import Signal, TradingStrategy

@dataclass(frozen=True)
class BacktestResult:
    equity_curve: list[dict[str, float | str]]
    trades: list[dict[str, float | str]]
    metrics: dict[str, float]

@dataclass
class Backtester:
    config: AlgoConfig = AlgoConfig()
    def run(self, bars: list[Bar]) -> BacktestResult:
        self.config.validate(); rows = TradingStrategy(self.config.strategy).generate_signals(bars); risk = self.config.risk
        cash = risk.starting_cash; quantity = entry_price = stop_price = take_profit = 0.0
        trades: list[dict[str, float | str]] = []; equity_curve: list[dict[str, float | str]] = []
        for row in rows:
            if row["atr"] is None: continue
            price = float(row["close"]); atr_value = max(float(row["atr"]), price * 0.001); exit_reason = ""
            if quantity > 0:
                if float(row["low"]) <= stop_price: price = stop_price; exit_reason = "stop"
                elif float(row["high"]) >= take_profit: price = take_profit; exit_reason = "take_profit"
                elif row["signal"] == Signal.SELL.value: exit_reason = "signal"
                if exit_reason:
                    proceeds = quantity * price; commission = proceeds * risk.commission_rate; cash += proceeds - commission
                    trades[-1].update(exit_time=str(row["timestamp"]), exit_price=price, exit_reason=exit_reason, pnl=(price - entry_price) * quantity - commission)
                    quantity = 0.0
            if quantity == 0 and row["signal"] == Signal.BUY.value:
                stop_distance = risk.atr_stop_multiple * atr_value
                quantity = max(0.0, min((cash * risk.risk_per_trade) / stop_distance, (cash * risk.max_position_fraction) / price))
                if quantity > 0:
                    entry_price = price; stop_price = price - stop_distance; take_profit = price + stop_distance * risk.reward_to_risk
                    cost = quantity * price; commission = cost * risk.commission_rate; cash -= cost + commission
                    trades.append({"entry_time": str(row["timestamp"]), "entry_price": entry_price, "quantity": quantity, "stop_price": stop_price, "take_profit": take_profit, "entry_commission": commission})
            equity_curve.append({"timestamp": str(row["timestamp"]), "cash": cash, "position": quantity, "equity": cash + quantity * float(row["close"])})
        return BacktestResult(equity_curve, trades, self._metrics(equity_curve, trades, risk.starting_cash))
    @staticmethod
    def _metrics(equity_curve: list[dict[str, float | str]], trades: list[dict[str, float | str]], starting_cash: float) -> dict[str, float]:
        if not equity_curve: return {"total_return": 0.0, "max_drawdown": 0.0, "trade_count": 0.0, "win_rate": 0.0}
        equities = [float(row["equity"]) for row in equity_curve]; peak = equities[0]; max_drawdown = 0.0
        for equity in equities:
            peak = max(peak, equity); max_drawdown = min(max_drawdown, (equity - peak) / peak)
        closed = [trade for trade in trades if "pnl" in trade]; wins = [trade for trade in closed if float(trade["pnl"]) > 0]
        return {"total_return": equities[-1] / starting_cash - 1, "max_drawdown": max_drawdown, "trade_count": float(len(closed)), "win_rate": len(wins) / len(closed) if closed else 0.0}
