import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
from crypto_monitor.config import DEFAULT_CONFIG
from crypto_monitor.quality import inspect_feed_quality
from crypto_monitor.runner import HourlyMonitorRunner

class QualityTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)

    def test_canonicalizes_binance_symbol_and_counts_closed_candle(self):
        opened = self.now - timedelta(hours=2)
        closed = opened + timedelta(hours=1) - timedelta(milliseconds=1)
        feed = {"read_only": True, "data": [{"symbol": "BTCUSDT", "interval": "1h",
            "timestamp": opened.isoformat(), "close_timestamp": closed.isoformat()}], "unavailable": []}
        result = inspect_feed_quality(feed, symbols=("BTCUSD",), intervals=("1h",), now=self.now)
        self.assertEqual(result["current_pairs"], 1)
        self.assertEqual(result["records"][0]["symbol"], "BTCUSD")
        self.assertEqual(result["coverage_pct"], 100.0)

    def test_detects_missing_hourly_candle(self):
        start, rows = self.now - timedelta(hours=4), []
        for offset in (0, 1, 3):
            opened = start + timedelta(hours=offset)
            closed = opened + timedelta(hours=1) - timedelta(milliseconds=1)
            rows.append({"symbol": "BTCUSDT", "interval": "1h",
                "timestamp": opened.isoformat(), "close_timestamp": closed.isoformat()})
        result = inspect_feed_quality({"read_only": True, "data": rows, "unavailable": []},
            symbols=("BTCUSD",), intervals=("1h",), now=self.now)
        self.assertIn("candle_gaps", result["records"][0]["reasons"])
        self.assertEqual(result["records"][0]["estimated_missing_candles"], 1)

    def test_missing_data_is_not_counted_as_current(self):
        result = inspect_feed_quality({"read_only": True, "data": [], "unavailable": []},
            symbols=("BTCUSD",), intervals=("1h",), now=self.now)
        self.assertEqual(result["coverage_pct"], 0.0)
        self.assertIsNone(result["records"][0]["age_seconds"])

class RunnerTests(unittest.TestCase):
    def test_runs_once_per_utc_hour(self):
        clock = Mock(return_value=datetime(2026, 12, 4, 12, 15, tzinfo=timezone.utc))
        service = Mock()
        service.run_cycle.return_value = {"status": "ok"}
        runner = HourlyMonitorRunner(service=service, config=DEFAULT_CONFIG, clock=clock)
        self.assertEqual(runner.run_once()["status"], "ok")
        self.assertIsNone(runner.run_once())
        service.run_cycle.assert_called_once()

    def test_force_allows_manual_second_run(self):
        clock = Mock(return_value=datetime(2026, 12, 4, 12, 15, tzinfo=timezone.utc))
        service = Mock()
        service.run_cycle.return_value = {"status": "ok"}
        runner = HourlyMonitorRunner(service=service, clock=clock)
        runner.run_once()
        runner.run_once(force=True)
        self.assertEqual(service.run_cycle.call_count, 2)

    def test_rejects_naive_clock(self):
        runner = HourlyMonitorRunner(service=Mock(), clock=lambda: datetime(2026, 12, 4))
        with self.assertRaises(ValueError):
            runner.run_once()

if __name__ == "__main__":
    unittest.main()
