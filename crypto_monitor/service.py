"""Orchestration layer; injectable feed keeps tests deterministic and offline."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
from global_markets.alerts import build_technical_alerts
from global_markets.crypto_feed import CryptoWatchlistFeed
from global_markets.market_analysis import analyze_feed
from .config import DEFAULT_CONFIG, MonitorConfig
from .contracts import build_alert_contract, build_cycle_payload

IMPORTANT_ALERT_TYPES = {"confirmed_trend", "relative_strength_outperformance"}

class CryptoMonitorService:
    def __init__(self, *, feed: Any | None = None, config: MonitorConfig = DEFAULT_CONFIG):
        config.validate()
        self.config = config
        self.feed = feed or CryptoWatchlistFeed()

    def run_cycle(self, *, now: datetime | None = None, run_id: str | None = None) -> dict:
        """Fetch read-only public candles and return a validated cycle payload.

        Scheduling, persistence and notifications are intentionally external
        to this Sprint 0 service skeleton.
        """
        observed_at = now or datetime.now(timezone.utc)
        if observed_at.tzinfo is None:
            raise ValueError("now must be timezone-aware")
        feed_result = self.feed.fetch(symbols=self.config.universe, intervals=self.config.candle_intervals, limit=self.config.candle_limit)
        report = analyze_feed(feed_result, now=observed_at)
        technical_alerts = build_technical_alerts(report)
        important = [build_alert_contract(item) for item in technical_alerts if item.get("event_type") in IMPORTANT_ALERT_TYPES]
        freshness = report.get("freshness", [])
        available_assets = {item.get("canonical_symbol") or item.get("symbol") for item in freshness if item.get("status") == "current"}
        quality = {"requested_assets": len(self.config.universe), "assets_with_current_data": len(available_assets), "coverage_pct": round(100 * len(available_assets) / len(self.config.universe), 2), "freshness": freshness, "provider_unavailable": feed_result.get("unavailable", []), "read_only": feed_result.get("read_only") is True}
        status = "ok" if len(available_assets) == len(self.config.universe) else ("partial" if available_assets else "rejected")
        return build_cycle_payload(run_id=run_id or str(uuid4()), scheduled_at=observed_at, observed_at=observed_at, universe=self.config.universe, status=status, data_quality=quality, analyses=report.get("analyses", []), important_alerts=important)
