import unittest
from datetime import datetime, timezone
from unittest.mock import Mock
from crypto_monitor.config import DEFAULT_CONFIG, MonitorConfig, WATCHLIST
from crypto_monitor.contracts import build_cycle_payload, validate_cycle_payload
from crypto_monitor.service import CryptoMonitorService

class CryptoMonitorConfigTests(unittest.TestCase):
    def test_approved_configuration_is_fixed_and_safe(self):
        DEFAULT_CONFIG.validate()
        self.assertEqual(len(WATCHLIST), 7)
        self.assertEqual(DEFAULT_CONFIG.interval_minutes, 60)
        self.assertEqual(DEFAULT_CONFIG.ingestion_intervals, ("1h", "4h", "1d"))
        self.assertEqual(DEFAULT_CONFIG.analysis_intervals, ("4h", "1d"))
        self.assertEqual(DEFAULT_CONFIG.alert_policy, "important")
        self.assertTrue(DEFAULT_CONFIG.simulation_only)
        self.assertFalse(DEFAULT_CONFIG.order_execution_enabled)
        self.assertFalse(DEFAULT_CONFIG.persistence_enabled)

    def test_rejects_non_seven_asset_universe(self):
        with self.assertRaises(ValueError):
            MonitorConfig(universe=("BTCUSD",)).validate()

    def test_rejects_live_execution_or_persistence(self):
        with self.assertRaises(ValueError):
            MonitorConfig(order_execution_enabled=True).validate()
        with self.assertRaises(ValueError):
            MonitorConfig(persistence_enabled=True).validate()

class CryptoMonitorContractTests(unittest.TestCase):
    def test_builds_and_validates_simulation_cycle(self):
        now = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
        payload = build_cycle_payload(run_id="test-run", scheduled_at=now, observed_at=now,
            universe=WATCHLIST, status="partial", data_quality={}, analyses=[], important_alerts=[])
        validate_cycle_payload(payload)
        self.assertEqual(payload["execution_mode"], "simulation")
        self.assertIs(payload["orders_enabled"], False)

    def test_rejects_naive_timestamps(self):
        with self.assertRaises(ValueError):
            build_cycle_payload(run_id="test-run", scheduled_at=datetime(2026, 12, 4),
                observed_at=datetime(2026, 12, 4, tzinfo=timezone.utc), universe=WATCHLIST,
                status="ok", data_quality={}, analyses=[], important_alerts=[])

    def test_rejects_payload_that_claims_live_execution(self):
        now = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
        payload = build_cycle_payload(run_id="test-run", scheduled_at=now, observed_at=now,
            universe=WATCHLIST, status="ok", data_quality={}, analyses=[], important_alerts=[])
        payload["orders_enabled"] = True
        with self.assertRaises(ValueError):
            validate_cycle_payload(payload)

class CryptoMonitorServiceTests(unittest.TestCase):
    def test_service_calls_injected_feed_with_approved_scope(self):
        now = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)
        feed = Mock()
        feed.fetch.return_value = {"read_only": True, "data": [], "unavailable": []}
        result = CryptoMonitorService(feed=feed).run_cycle(now=now, run_id="offline-test")
        feed.fetch.assert_called_once_with(symbols=WATCHLIST, intervals=("1h", "4h", "1d"), limit=200)
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(result["data_quality"]["coverage_pct"], 0.0)
        self.assertEqual(result["execution_mode"], "simulation")
        self.assertFalse(result["orders_enabled"])

    def test_service_rejects_naive_clock(self):
        with self.assertRaises(ValueError):
            CryptoMonitorService(feed=Mock()).run_cycle(now=datetime(2026, 12, 4))

if __name__ == "__main__":
    unittest.main()
