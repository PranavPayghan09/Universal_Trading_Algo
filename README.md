# Universal Trading Algo

A small, configurable Python toolkit for researching a long-only trading
algorithm. It includes CSV market-data loading, technical indicators, a default
trend/momentum strategy, risk-based position sizing, ATR stops, take-profit
handling, and a backtesting CLI.

> This project is for research and education only. It is not financial advice.

## Features

- OHLCV CSV ingestion with schema and value validation.
- EMA, RSI, and ATR indicators.
- Default strategy: fast/slow EMA crossovers filtered by RSI momentum.
- Risk controls: fixed account risk per trade, max position allocation,
  commission modeling, ATR stop loss, and configurable reward-to-risk target.
- Backtest outputs: equity curve, trade ledger, total return, max drawdown,
  trade count, and win rate.

## Install

```bash
python -m pip install -e .
```

## Run a backtest

```bash
uta examples/sample_ohlcv.csv --fast-window 3 --slow-window 6
```

or without installing the script:

```bash
python -m universal_trading_algo.cli examples/sample_ohlcv.csv --fast-window 3 --slow-window 6
```

## CSV format

Input files must contain these columns:

```text
timestamp,open,high,low,close,volume
```

Timestamps are sorted lexicographically; use ISO-8601 timestamps for chronological ordering.

## Development

```bash
python -m unittest discover -s tests -v
```
