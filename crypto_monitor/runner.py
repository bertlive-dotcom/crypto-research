"""Small hourly runner; scheduling is local and never enables trade execution."""
from __future__ import annotations
import time
from datetime import datetime, timedelta, timezone
from typing import Callable, Any
from .config import DEFAULT_CONFIG, MonitorConfig
from .service import CryptoMonitorService

class HourlyMonitorRunner:
    def __init__(self, service: Any | None = None, *, config: MonitorConfig = DEFAULT_CONFIG,
                 clock: Callable[[], datetime] | None = None,
                 sleeper: Callable[[float], None] = time.sleep):
        config.validate()
        self.config = config
        self.service = service or CryptoMonitorService(config=config)
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.sleeper = sleeper
        self._last_run_hour: str | None = None

    def run_once(self, *, force: bool = False) -> dict | None:
        now = self.clock()
        if now.tzinfo is None:
            raise ValueError("runner clock must be timezone-aware")
        hour_key = now.astimezone(timezone.utc).strftime("%Y-%m-%dT%H")
        if not force and hour_key == self._last_run_hour:
            return None
        result = self.service.run_cycle(now=now)
        self._last_run_hour = hour_key
        return result

    def seconds_until_next_hour(self) -> float:
        now = self.clock()
        if now.tzinfo is None:
            raise ValueError("runner clock must be timezone-aware")
        now = now.astimezone(timezone.utc)
        next_hour = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
        return max(0.0, (next_hour - now).total_seconds())

    def run_forever(self, *, stop: Callable[[], bool] | None = None) -> None:
        should_stop = stop or (lambda: False)
        while not should_stop():
            self.run_once()
            if should_stop():
                break
            self.sleeper(self.seconds_until_next_hour())
