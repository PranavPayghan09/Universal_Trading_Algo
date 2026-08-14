"""Technical indicators implemented with the Python standard library."""
from __future__ import annotations
from .data import Bar

def ema(values: list[float], window: int) -> list[float | None]:
    output: list[float | None] = [None] * len(values)
    if len(values) < window: return output
    alpha = 2 / (window + 1)
    current = sum(values[:window]) / window
    output[window - 1] = current
    for index in range(window, len(values)):
        current = values[index] * alpha + current * (1 - alpha)
        output[index] = current
    return output

def rsi(values: list[float], window: int) -> list[float | None]:
    output: list[float | None] = [None] * len(values)
    if len(values) <= window: return output
    gains: list[float] = []; losses: list[float] = []
    for index in range(1, window + 1):
        change = values[index] - values[index - 1]
        gains.append(max(change, 0)); losses.append(max(-change, 0))
    avg_gain = sum(gains) / window; avg_loss = sum(losses) / window
    output[window] = 100.0 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))
    for index in range(window + 1, len(values)):
        change = values[index] - values[index - 1]
        avg_gain = (avg_gain * (window - 1) + max(change, 0)) / window
        avg_loss = (avg_loss * (window - 1) + max(-change, 0)) / window
        output[index] = 100.0 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))
    return output

def atr(bars: list[Bar], window: int) -> list[float | None]:
    ranges: list[float] = []
    for index, bar in enumerate(bars):
        previous_close = bars[index - 1]["close"] if index else bar["close"]
        ranges.append(max(bar["high"] - bar["low"], abs(bar["high"] - previous_close), abs(bar["low"] - previous_close)))
    return ema(ranges, window)
