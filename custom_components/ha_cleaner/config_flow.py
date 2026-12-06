"""Config flow for Home Assistant Cleaner."""
from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import callback


class HACleanerConfigFlow(config_entries.ConfigFlow, domain="ha_cleaner"):
    """Handle a config flow for Home Assistant Cleaner."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Create a single local instance."""
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Home Assistant Cleaner", data={})
        return self.async_show_form(step_id="user")

