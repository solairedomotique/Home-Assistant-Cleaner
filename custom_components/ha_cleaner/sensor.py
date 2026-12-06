"""Diagnostic summary sensors for Home Assistant Cleaner."""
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
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([
        HACleanerSensor(coordinator, "sensor_count", "Capteurs", "mdi:thermometer"),
        HACleanerSensor(coordinator, "automation_count", "Automatisations", "mdi:robot"),
    ])


class HACleanerSensor(CoordinatorEntity, SensorEntity):
    """Expose one diagnostic list and its count."""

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
        list_key = "sensors" if self._key == "sensor_count" else "automations"
        return {
            "entities": self.coordinator.data.get(list_key, []),
            "last_scan": self.coordinator.data.get("scan_time"),
        }
