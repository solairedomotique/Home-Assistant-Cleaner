# Home Assistant Cleaner

A read-only Home Assistant integration by **Solaire Domotique**.

> Early development — version 0.1.0. This first version inventories entities and reports disabled, unavailable, and missing-state entities. It does not delete or modify anything.

## Current features

- Counts registered entities and enabled entities.
- Lists entities disabled in the entity registry.
- Lists enabled entities whose state is `unavailable` or `unknown`.
- Reports enabled registry entries for which no state is currently available.
- Refreshes automatically every 10 minutes.
- Exposes results as Home Assistant sensors and sensor attributes.

## Installation

### Manual
Copy `custom_components/ha_cleaner` into the `custom_components` directory of your Home Assistant configuration, restart Home Assistant, then add **Home Assistant Cleaner** from Settings → Devices & services.

### HACS
This repository is intended to be added to HACS as a custom integration. A tagged release and validation are still required before treating it as a stable published integration.

## Safety

This integration is read-only. It never removes entities, devices, integrations, automations, scripts, or dashboards.

An entity being unavailable, unknown, or disabled does **not** necessarily mean it is unused. This version does not claim to detect unused entities or references in automations and dashboards.

## Roadmap

- V0.1.0: read-only entity inventory and diagnostic counts.
- V0.2.0: reference analysis for automations, scripts, and dashboard configuration, with explicit limitations.
- V0.3.0: guided cleanup proposals, always requiring manual confirmation.

## Project

Created by [Solaire Domotique](https://www.youtube.com/@SolaireDomotique).
