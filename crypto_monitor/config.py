"""Immutable defaults for AI CORE Crypto Market Monitor v1."""
from __future__ import annotations
from dataclasses import dataclass

WATCHLIST = ("BTCUSD", "ETHUSD", "SOLUSD", "LINKUSD", "XLMUSD", "SUIUSD", "HYPEUSD")

@dataclass(frozen=True)
class MonitorConfig:
    name: str = "ai-core-crypto-market-monitor"
    version: str = "1.0.0"
    universe: tuple[str, ...] = WATCHLIST
    interval_minutes: int = 60
    ingestion_intervals: tuple[str, ...] = ("1h", "4h", "1d")
    analysis_intervals: tuple[str, ...] = ("4h", "1d")
    candle_limit: int = 200
    alert_policy: str = "important"
    simulation_only: bool = True
    read_only_market_data: bool = True
    order_execution_enabled: bool = False
    persistence_enabled: bool = False

    def validate(self) -> None:
        if len(self.universe) != 7 or len(set(self.universe)) != 7:
            raise ValueError("v1 requires exactly seven unique canonical crypto symbols")
        if self.interval_minutes != 60:
            raise ValueError("v1 monitor cadence is fixed at 60 minutes")
        if self.ingestion_intervals != ("1h", "4h", "1d"):
            raise ValueError("v1 ingestion intervals must be 1h, 4h and 1d")
        if self.analysis_intervals != ("4h", "1d"):
            raise ValueError("v1 analysis intervals are closed 4h and 1d candles")
        if self.alert_policy != "important":
            raise ValueError("v1 alert policy must be 'important'")
        if self.candle_limit < 120:
            raise ValueError("at least 120 candles are required for daily risk history")
        if not self.simulation_only or not self.read_only_market_data:
            raise ValueError("v1 must remain simulation-only and read-only")
        if self.order_execution_enabled or self.persistence_enabled:
            raise ValueError("v1 does not enable orders or persistence")

DEFAULT_CONFIG = MonitorConfig()
DEFAULT_CONFIG.validate()
