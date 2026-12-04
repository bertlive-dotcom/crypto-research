"""Versioned, provider-neutral contracts for monitor cycles and alerts."""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

CONTRACT_VERSION = "1.0"
REQUIRED_CYCLE_FIELDS = {"contract_version", "monitor", "run_id", "scheduled_at", "observed_at", "universe", "status", "data_quality", "analyses", "important_alerts", "execution_mode", "orders_enabled"}

def utc_iso(value: datetime | None = None) -> str:
    current = value or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("timestamps must be timezone-aware")
    return current.astimezone(timezone.utc).isoformat()

def build_cycle_payload(*, run_id: str, scheduled_at: datetime, observed_at: datetime, universe: tuple[str, ...], status: str, data_quality: dict[str, Any], analyses: list[dict[str, Any]], important_alerts: list[dict[str, Any]]) -> dict[str, Any]:
    if not run_id.strip():
        raise ValueError("run_id is required")
    if status not in {"ok", "partial", "rejected", "error"}:
        raise ValueError("unsupported cycle status")
    payload = {"contract_version": CONTRACT_VERSION, "monitor": "ai-core-crypto-market-monitor", "run_id": run_id, "scheduled_at": utc_iso(scheduled_at), "observed_at": utc_iso(observed_at), "universe": list(universe), "status": status, "data_quality": data_quality, "analyses": analyses, "important_alerts": important_alerts, "execution_mode": "simulation", "orders_enabled": False}
    validate_cycle_payload(payload)
    return payload

def validate_cycle_payload(payload: dict[str, Any]) -> None:
    missing = REQUIRED_CYCLE_FIELDS.difference(payload)
    if missing:
        raise ValueError(f"cycle payload missing fields: {sorted(missing)}")
    if payload["contract_version"] != CONTRACT_VERSION:
        raise ValueError("unsupported contract version")
    if payload["execution_mode"] != "simulation" or payload["orders_enabled"] is not False:
        raise ValueError("live execution is forbidden by this contract")
    if len(payload["universe"]) != 7 or len(set(payload["universe"])) != 7:
        raise ValueError("cycle must describe exactly seven unique assets")
    for key in ("scheduled_at", "observed_at"):
        parsed = datetime.fromisoformat(payload[key].replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError(f"{key} must be timezone-aware")

def build_alert_contract(alert: dict[str, Any]) -> dict[str, Any]:
    required = ("dedupe_key", "event_type", "asset", "label", "detail")
    if any(not alert.get(key) for key in required):
        raise ValueError("alert is missing a required field")
    return {"alert_id": alert["dedupe_key"], "event_type": alert["event_type"], "asset": alert["asset"], "priority": "important", "label": alert["label"], "detail": alert["detail"], "observed_at": alert.get("daily_close") or alert.get("four_hour_close"), "source": "technical_rules"}
