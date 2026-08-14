"""Market data loading and validation."""
from __future__ import annotations
import csv
from pathlib import Path
from typing import TypedDict

class Bar(TypedDict):
    timestamp: str; open: float; high: float; low: float; close: float; volume: float

REQUIRED_COLUMNS = {"timestamp", "open", "high", "low", "close", "volume"}

def load_ohlcv_csv(path: str | Path) -> list[Bar]:
    with Path(path).open(newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS.difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {sorted(missing)}")
        bars: list[Bar] = []
        for row in reader:
            bar = Bar(timestamp=row["timestamp"], open=float(row["open"]), high=float(row["high"]), low=float(row["low"]), close=float(row["close"]), volume=float(row["volume"]))
            if min(bar["open"], bar["high"], bar["low"], bar["close"]) <= 0:
                raise ValueError("OHLC prices must be positive")
            if bar["volume"] < 0:
                raise ValueError("volume cannot be negative")
            bars.append(bar)
    return sorted(bars, key=lambda bar: bar["timestamp"])
