"""Diagnostic scanner for sensors and automations."""
from __future__ import annotations
from datetime import datetime, timezone
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

def _iso(value):
    if value is None: return None
    if isinstance(value, datetime):
        if value.tzinfo is None: value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return str(value)

def _age_days(value):
    if value is None: return None
    if value.tzinfo is None: value = value.replace(tzinfo=timezone.utc)
    return round(max(0.0, (datetime.now(timezone.utc)-value).total_seconds())/86400, 1)

async def async_scan(hass: HomeAssistant) -> dict:
    registry = er.async_get(hass)
    states = {s.entity_id:s for s in hass.states.async_all()}
    sensors, automations = [], []
    for entry in registry.entities.values():
        entity_id=entry.entity_id
        domain=entity_id.split(".",1)[0]
        state=states.get(entity_id)
        disabled=entry.disabled_by is not None
        if domain in ("sensor","binary_sensor"):
            reported=getattr(state,"last_reported",None) if state else None
            changed=getattr(state,"last_changed",None) if state else None
            sensors.append({"entity_id":entity_id,"name":(state.attributes.get("friendly_name") if state else None) or entity_id,
                "platform":entry.platform,"state":state.state if state else None,
                "status":"disabled" if disabled else ("no_state" if state is None else "unavailable" if state.state=="unavailable" else "unknown" if state.state=="unknown" else "available"),
                "last_reported":_iso(reported),"last_changed":_iso(changed),"inactive_days":_age_days(reported or changed),
                "disabled_by":str(entry.disabled_by) if disabled else None})
        elif domain=="automation":
            triggered=state.attributes.get("last_triggered") if state else None
            if isinstance(triggered,str):
                try: triggered=datetime.fromisoformat(triggered.replace("Z","+00:00"))
                except ValueError: triggered=None
            automations.append({"entity_id":entity_id,"name":(state.attributes.get("friendly_name") if state else None) or entity_id,
                "platform":entry.platform,"state":state.state if state else None,
                "status":"disabled" if disabled else ("no_state" if state is None else "never_triggered" if triggered is None else "triggered"),
                "last_triggered":_iso(triggered),"inactive_days":_age_days(triggered),"automation_id":entry.unique_id})
    for rows in (sensors,automations):
        rows.sort(key=lambda x:x["inactive_days"] if x["inactive_days"] is not None else -1,reverse=True)
    return {"sensor_count":len(sensors),"automation_count":len(automations),"sensors":sensors,"automations":automations,
        "scan_time":datetime.now(timezone.utc).isoformat()}
