"""Read-only diagnostic scanner for sensors and automations."""
from __future__ import annotations

from datetime import datetime, timezone
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


def _iso(value) -> str | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return str(value)


def _age_days(value: datetime | None) -> float | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return round(max(0.0, (datetime.now(timezone.utc) - value).total_seconds()) / 86400, 1)


async def async_scan(hass: HomeAssistant) -> dict:
    """Collect sensor and automation activity without changing anything."""
    registry = er.async_get(hass)
    registry_entries = {entry.entity_id: entry for entry in registry.entities.values()}
    states = {state.entity_id: state for state in hass.states.async_all()}

    sensor_rows = []
    automation_rows = []
    for entity_id, entry in registry_entries.items():
        domain = entity_id.split(".", 1)[0]
        state = states.get(entity_id)
        disabled = entry.disabled_by is not None

        if domain in ("sensor", "binary_sensor"):
            reported = getattr(state, "last_reported", None) if state else None
            changed = getattr(state, "last_changed", None) if state else None
            activity = reported or changed
            sensor_rows.append({
                "entity_id": entity_id,
                "platform": entry.platform,
                "state": state.state if state else None,
                "status": "disabled" if disabled else (
                    "no_state" if state is None else
                    "unavailable" if state.state == "unavailable" else
                    "unknown" if state.state == "unknown" else "available"
                ),
                "last_reported": _iso(reported),
                "last_changed": _iso(changed),
                "inactive_days": _age_days(activity),
                "disabled_by": str(entry.disabled_by) if disabled else None,
            })

        elif domain == "automation":
            raw_triggered = state.attributes.get("last_triggered") if state else None
            if isinstance(raw_triggered, str):
                try:
                    raw_triggered = datetime.fromisoformat(raw_triggered.replace("Z", "+00:00"))
                except ValueError:
                    raw_triggered = None
            automation_rows.append({
                "entity_id": entity_id,
                "platform": entry.platform,
                "state": state.state if state else None,
                "status": "disabled" if disabled else (
                    "no_state" if state is None else
                    "never_triggered" if raw_triggered is None else "triggered"
                ),
                "last_triggered": _iso(raw_triggered),
                "inactive_days": _age_days(raw_triggered),
                "disabled_by": str(entry.disabled_by) if disabled else None,
            })

    sensor_rows.sort(key=lambda row: row["inactive_days"] if row["inactive_days"] is not None else -1, reverse=True)
    automation_rows.sort(key=lambda row: row["inactive_days"] if row["inactive_days"] is not None else -1, reverse=True)

    return {
        "sensor_count": len(sensor_rows),
        "automation_count": len(automation_rows),
        "sensors": sensor_rows,
        "automations": automation_rows,
        "scan_time": datetime.now(timezone.utc).isoformat(),
    }
