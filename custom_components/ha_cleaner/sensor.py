"""Diagnostic sensors for Home Assistant Cleaner."""
from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities,
) -> None:
    """Set up diagnostic sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        HACleanerSensor(coordinator, "total_entities", "Total entities", "mdi:database"),
        HACleanerSensor(coordinator, "enabled_entities", "Enabled entities", "mdi:check-circle-outline"),
        HACleanerSensor(coordinator, "disabled_entities", "Disabled entities", "mdi:eye-off"),
        HACleanerSensor(coordinator, "unavailable_entities", "Unavailable entities", "mdi:alert-circle-outline"),
        HACleanerSensor(coordinator, "missing_state_entities", "Entities without state", "mdi:help-circle-outline"),
    ])


class HACleanerSensor(CoordinatorEntity, SensorEntity):
    """Expose one count from the scan."""

    _attr_has_entity_name = True

    def __init__(self, coordinator, key: str, name: str, icon: str) -> None:
        super().__init__(coordinator)
        self._key = key
        self._attr_name = name
        self._attr_icon = icon
        self._attr_unique_id = f"ha_cleaner_{key}"

    @property
    def native_value(self):
        return self.coordinator.data.get(self._key, 0)

    @property
    def extra_state_attributes(self):
        attribute_keys = {
            "disabled_entities": "disabled",
            "unavailable_entities": "unavailable",
            "missing_state_entities": "missing_state",
        }
        key = attribute_keys.get(self._key)
        if key:
            return {"entities": self.coordinator.data.get(key, [])}
        return {}
