"""Canonicalized ingestion coverage, freshness, duplicate and gap checks."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from global_markets.crypto_feed import BINANCE_SPOT_PAIRS

INTERVAL_SECONDS = {"1h": 3600, "4h": 14400, "1d": 86400}
MAX_AGE_SECONDS = {"1h": 2 * 3600 + 300, "4h": 8 * 3600, "1d": 36 * 3600}

def _parse(value: Any) -> datetime | None:
    if not value:
        return None
    try:
        result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if result.tzinfo is None:
            return None
        return result.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None

def inspect_feed_quality(feed_result: dict, *, symbols: tuple[str, ...],
                         intervals: tuple[str, ...], now: datetime | None = None) -> dict:
    """Only fully closed candles count; missing values are never coerced to zero."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("quality clock must be timezone-aware")
    current = current.astimezone(timezone.utc)
    pair_to_canonical = {pair: canonical for canonical, pair in BINANCE_SPOT_PAIRS.items()}
    grouped: dict[tuple[str, str], list[dict]] = {}
    for row in feed_result.get("data", []):
        canonical = pair_to_canonical.get(str(row.get("symbol", "")).upper())
        if canonical and row.get("interval"):
            grouped.setdefault((canonical, row["interval"]), []).append(row)
    unavailable = {
        (str(item.get("symbol", "")).upper(), item.get("interval")): item.get("reason", "provider_unavailable")
        for item in feed_result.get("unavailable", [])
    }
    records = []
    for canonical in symbols:
        for interval in intervals:
            raw_rows = grouped.get((canonical, interval), [])
            closed, malformed = [], 0
            for row in raw_rows:
                opened, close = _parse(row.get("timestamp")), _parse(row.get("close_timestamp"))
                if opened is None or close is None:
                    malformed += 1
                elif close <= current:
                    closed.append((opened, close))
            closed.sort(key=lambda item: item[0])
            reasons = []
            if malformed:
                reasons.append("malformed_candles")
            if not closed:
                reasons.append(unavailable.get((canonical, interval), "no_closed_candles"))
            seen, duplicates, gaps = set(), 0, 0
            for opened, _ in closed:
                if opened in seen:
                    duplicates += 1
                seen.add(opened)
            if duplicates:
                reasons.append("duplicate_candles")
            seconds = INTERVAL_SECONDS.get(interval)
            if seconds:
                for left, right in zip(closed, closed[1:]):
                    delta = (right[0] - left[0]).total_seconds()
                    if delta > seconds * 1.5:
                        gaps += max(1, round(delta / seconds) - 1)
                if gaps:
                    reasons.append("candle_gaps")
            latest = closed[-1][1] if closed else None
            age = (current - latest).total_seconds() if latest else None
            if age is not None and age > MAX_AGE_SECONDS.get(interval, 0):
                reasons.append("stale_data")
            records.append({
                "symbol": canonical, "interval": interval, "closed_candles": len(closed),
                "latest_candle_close": latest.isoformat() if latest else None,
                "age_seconds": round(age, 1) if age is not None else None,
                "duplicate_candles": duplicates, "estimated_missing_candles": gaps,
                "status": "current" if not reasons else "degraded",
                "reasons": sorted(set(reasons)),
            })
    total = len(records)
    current_count = sum(row["status"] == "current" for row in records)
    return {"requested_pairs": total, "current_pairs": current_count,
            "coverage_pct": round(100 * current_count / total, 2) if total else 0.0,
            "records": records, "read_only": feed_result.get("read_only") is True}
