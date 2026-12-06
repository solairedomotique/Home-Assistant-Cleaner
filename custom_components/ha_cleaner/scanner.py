"""Read-only inventory scanner."""
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


async def async_scan(hass: HomeAssistant) -> dict:
    """Collect a read-only snapshot of entity registry and current states."""
    registry = er.async_get(hass)
    states = hass.states.async_all()
    state_by_entity = {state.entity_id: state for state in states}
    entries = list(registry.entities.values())

    enabled = [entry for entry in entries if entry.disabled_by is None]
    disabled = [entry for entry in entries if entry.disabled_by is not None]

    unavailable = []
    missing_state = []
    for entry in enabled:
        state = state_by_entity.get(entry.entity_id)
        if state is None:
            missing_state.append(entry.entity_id)
        elif state.state in ("unavailable", "unknown"):
            unavailable.append({
                "entity_id": entry.entity_id,
                "state": state.state,
                "platform": entry.platform,
            })

    def describe(entry):
        return {
            "entity_id": entry.entity_id,
            "platform": entry.platform,
            "disabled_by": str(entry.disabled_by) if entry.disabled_by else None,
            "device_id": entry.device_id,
            "original_name": entry.original_name,
        }

    return {
        "total_entities": len(entries),
        "enabled_entities": len(enabled),
        "disabled_entities": len(disabled),
        "unavailable_entities": len(unavailable),
        "missing_state_entities": len(missing_state),
        "disabled": [describe(entry) for entry in disabled[:100]],
        "unavailable": unavailable[:100],
        "missing_state": missing_state[:100],
    }
