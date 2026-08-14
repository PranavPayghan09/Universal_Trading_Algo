"""Command-line interface for running backtests."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .backtester import Backtester
from .config import AlgoConfig, RiskConfig, StrategyConfig
from .data import load_ohlcv_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Universal Trading Algo backtester")
    parser.add_argument("csv", type=Path, help="Path to an OHLCV CSV file")
    parser.add_argument("--fast-window", type=int, default=10)
    parser.add_argument("--slow-window", type=int, default=30)
    parser.add_argument("--rsi-buy", type=float, default=55.0)
    parser.add_argument("--rsi-sell", type=float, default=45.0)
    parser.add_argument("--starting-cash", type=float, default=10_000.0)
    parser.add_argument("--risk-per-trade", type=float, default=0.01)
    parser.add_argument("--max-position-fraction", type=float, default=0.25)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    config = AlgoConfig(
        strategy=StrategyConfig(
            fast_window=args.fast_window,
            slow_window=args.slow_window,
            rsi_buy_threshold=args.rsi_buy,
            rsi_sell_threshold=args.rsi_sell,
        ),
        risk=RiskConfig(
            starting_cash=args.starting_cash,
            risk_per_trade=args.risk_per_trade,
            max_position_fraction=args.max_position_fraction,
        ),
    )
    result = Backtester(config).run(load_ohlcv_csv(args.csv))
    print(json.dumps(result.metrics, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
