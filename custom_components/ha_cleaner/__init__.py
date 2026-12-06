"""Home Assistant Cleaner integration."""
from __future__ import annotations
from datetime import timedelta
import logging
from pathlib import Path
import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.components import websocket_api
from homeassistant.components.frontend import async_register_panel
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .const import DOMAIN, PLATFORMS, SCAN_INTERVAL
from .scanner import async_scan

_LOGGER = logging.getLogger(__name__)
PANEL_URL = "/ha_cleaner/ha-cleaner-panel.js"

@websocket_api.websocket_command({vol.Required("type"): "ha_cleaner/refresh"})
@websocket_api.async_response
async def ws_refresh(hass: HomeAssistant, connection, msg):
    coordinator = _get_coordinator(hass)
    await coordinator.async_request_refresh()
    connection.send_result(msg["id"], {"success": True})

@websocket_api.websocket_command({vol.Required("type"): "ha_cleaner/remove_entity", vol.Required("entity_id"): str})
@websocket_api.async_response
async def ws_remove_entity(hass: HomeAssistant, connection, msg):
    entity_id = msg["entity_id"]
    if not entity_id.startswith(("sensor.", "binary_sensor.")):
        connection.send_error(msg["id"], "invalid_entity", "Only sensor entities can be removed")
        return
    registry = er.async_get(hass)
    if registry.async_get(entity_id) is None:
        connection.send_error(msg["id"], "not_found", "Entity is no longer in the registry")
        return
    registry.async_remove(entity_id)
    await _get_coordinator(hass).async_request_refresh()
    connection.send_result(msg["id"], {"success": True, "entity_id": entity_id})

def _get_coordinator(hass):
    entries = hass.data.get(DOMAIN, {})
    if not entries:
        raise ValueError("Cleaner is not configured")
    return next(iter(entries.values()))

async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    return True

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    async def _async_update_data():
        try:
            return await async_scan(hass)
        except Exception as err:
            _LOGGER.exception("Home Assistant Cleaner scan failed")
            raise UpdateFailed(f"Scan failed: {err}") from err
    coordinator = DataUpdateCoordinator(hass, _LOGGER, name=DOMAIN, update_method=_async_update_data,
        update_interval=timedelta(seconds=SCAN_INTERVAL))
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    websocket_api.async_register_command(hass, ws_refresh)
    websocket_api.async_register_command(hass, ws_remove_entity)
    www = Path(__file__).parent / "www"
    hass.http.register_static_path(PANEL_URL, str(www / "ha-cleaner-panel.js"), cache_headers=True)
    async_register_panel(hass, component_name="ha-cleaner-panel", sidebar_title="Cleaner",
        sidebar_icon="mdi:broom", frontend_url_path="ha-cleaner", config={},
        require_admin=True, js_url=PANEL_URL)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True

async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
