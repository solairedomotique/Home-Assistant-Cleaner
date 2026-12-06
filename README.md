# Home Assistant Cleaner

Home Assistant diagnostic integration by **Solaire Domotique**.

## V0.2.0 — sensor and automation diagnostics

Two separate diagnostic lists are exposed as Home Assistant entities:

- **Capteurs**: `sensor.*` and `binary_sensor.*`, current state, disabled status, last reported time when available, last state change, and estimated inactive days.
- **Automatisations**: `automation.*`, enabled/disabled status, last trigger time, never-triggered status, and days since last trigger.

The lists are available in the attributes of:
- the two entities named **Capteurs** and **Automatisations** created by the integration

The integration refreshes every five minutes.

## Important limitations

- A sensor's last reported timestamp is not guaranteed to represent a physical device heartbeat. Some integrations only report when a value changes or when the integration publishes an update.
- For automations, the inactivity calculation uses Home Assistant's `last_triggered` attribute. An automation that is event-driven or seasonal may legitimately remain unused for long periods.
- This version is **read-only**. It does not delete entities or automations. Deletion requires separate, explicit preview and confirmation workflows; deleting an entity-registry entry is not equivalent to deleting the underlying integration/device or the automation configuration.

## Installation

Copy `custom_components/ha_cleaner` into the Home Assistant `custom_components` directory, restart Home Assistant, then add **Home Assistant Cleaner** in Settings → Devices & services.

For HACS, add this repository as a custom repository of category Integration. A tagged release and validation are still required before broad publication.

## Project

[GitHub](https://github.com/solairedomotique/Home-Assistant-Cleaner) · [Solaire Domotique](https://www.youtube.com/@SolaireDomotique)
