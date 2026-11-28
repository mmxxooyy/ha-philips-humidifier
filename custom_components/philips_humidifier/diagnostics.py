from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import PhilipsHumidifierCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    return {
        "entry": {
            "title": entry.title,
            "host": entry.data.get("host"),
            "device_id": entry.data.get("device_id"),
            "local_key": "**REDACTED**",
            "scan_interval": entry.options.get(
                "scan_interval", entry.data.get("scan_interval")
            ),
        },
        "dps": coordinator.data,
    }
