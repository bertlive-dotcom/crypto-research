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
from .quality import inspect_feed_quality

IMPORTANT_ALERT_TYPES = {"confirmed_trend", "relative_strength_outperformance"}

class CryptoMonitorService:
    def __init__(self, *, feed: Any | None = None, config: MonitorConfig = DEFAULT_CONFIG):
        config.validate()
        self.config = config
        self.feed = feed or CryptoWatchlistFeed()

    def run_cycle(self, *, now: datetime | None = None, run_id: str | None = None) -> dict:
        """Fetch public candles, validate ingestion quality, then analyze 4h/1d.

        1h candles are checked for coverage/gaps but are not passed into the
        existing shared analyzer, whose supported analytics intervals remain
        4h and 1d. No writes, scheduler side effects or trade actions occur.
        """
        observed_at = now or datetime.now(timezone.utc)
        if observed_at.tzinfo is None:
            raise ValueError("now must be timezone-aware")
        feed_result = self.feed.fetch(
            symbols=self.config.universe,
            intervals=self.config.ingestion_intervals,
            limit=self.config.candle_limit,
        )
        if feed_result.get("read_only") is not True:
            raise ValueError("market-data provider must explicitly declare read_only=True")
        quality = inspect_feed_quality(
            feed_result, symbols=self.config.universe,
            intervals=self.config.ingestion_intervals, now=observed_at,
        )
        analysis_feed = dict(feed_result)
        analysis_feed["data"] = [
            row for row in feed_result.get("data", [])
            if row.get("interval") in self.config.analysis_intervals
        ]
        report = analyze_feed(analysis_feed, now=observed_at)
        technical_alerts = build_technical_alerts(report)
        important = [
            build_alert_contract(item) for item in technical_alerts
            if item.get("event_type") in IMPORTANT_ALERT_TYPES
        ]
        quality["analysis_freshness"] = report.get("freshness", [])
        quality["provider_unavailable"] = feed_result.get("unavailable", [])
        status = "ok" if quality["coverage_pct"] == 100 else (
            "partial" if quality["current_pairs"] else "rejected"
        )
        return build_cycle_payload(
            run_id=run_id or str(uuid4()), scheduled_at=observed_at,
            observed_at=observed_at, universe=self.config.universe,
            status=status, data_quality=quality,
            analyses=report.get("analyses", []), important_alerts=important,
        )
