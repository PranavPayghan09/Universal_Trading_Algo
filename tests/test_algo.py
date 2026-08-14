from pathlib import Path
import unittest
from universal_trading_algo.backtester import Backtester
from universal_trading_algo.config import AlgoConfig, StrategyConfig
from universal_trading_algo.data import load_ohlcv_csv
from universal_trading_algo.strategy import TradingStrategy

class AlgoTest(unittest.TestCase):
    def sample_bars(self):
        return load_ohlcv_csv(Path("examples/sample_ohlcv.csv"))
    def test_load_ohlcv_csv_validates_required_columns(self):
        bad_csv = Path("/tmp/bad_ohlcv.csv"); bad_csv.write_text("timestamp,open\n2024-01-01,100\n")
        with self.assertRaisesRegex(ValueError, "missing required columns"):
            load_ohlcv_csv(bad_csv)
    def test_strategy_adds_indicators_and_signals(self):
        config = StrategyConfig(fast_window=3, slow_window=6, rsi_window=3, atr_window=3)
        signals = TradingStrategy(config).generate_signals(self.sample_bars())
        self.assertTrue({"fast_ema", "slow_ema", "rsi", "atr", "signal"}.issubset(signals[-1]))
        self.assertTrue(all(row["signal"] in {"buy", "sell", "hold"} for row in signals))
    def test_backtester_returns_metrics_and_equity_curve(self):
        config = AlgoConfig(strategy=StrategyConfig(fast_window=3, slow_window=6, rsi_window=3, atr_window=3))
        result = Backtester(config).run(self.sample_bars())
        self.assertTrue(result.equity_curve)
        self.assertEqual(set(result.metrics), {"total_return", "max_drawdown", "trade_count", "win_rate"})
        self.assertLessEqual(result.metrics["max_drawdown"], 0)

if __name__ == "__main__":
    unittest.main()
