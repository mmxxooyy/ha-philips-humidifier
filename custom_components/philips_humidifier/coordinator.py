from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import PhilipsHumidifierClient, PhilipsHumidifierConnectionError
from .const import (
    CONF_DEVICE_ID,
    CONF_LOCAL_KEY,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

type HumidifierDps = dict[str, Any]

_LOGGER = logging.getLogger(__name__)


class PhilipsHumidifierCoordinator(DataUpdateCoordinator[HumidifierDps]):
    config_entry: ConfigEntry
    device_id: str

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        interval = int(
            entry.options.get(
                CONF_SCAN_INTERVAL,
                entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            )
        )
        super().__init__(
            hass,
            logger=_LOGGER,
            name=f"{DOMAIN}_{entry.entry_id}",
            config_entry=entry,
            update_interval=timedelta(seconds=interval),
            always_update=False,
        )
        self.config_entry = entry
        self.device_id = entry.data[CONF_DEVICE_ID]
        self.client = PhilipsHumidifierClient(
            entry.data["host"],
            self.device_id,
            entry.data[CONF_LOCAL_KEY],
        )
        self._io_lock = asyncio.Lock()

    @staticmethod
    def _normalize_dps(dps: dict[Any, Any]) -> HumidifierDps:
        return {str(key): value for key, value in dps.items()}

    async def _async_update_data(self) -> HumidifierDps:
        try:
            async with self._io_lock:
                status = await self.hass.async_add_executor_job(self.client.status)
        except (PhilipsHumidifierConnectionError, OSError, TimeoutError) as err:
            raise UpdateFailed(f"Unable to read humidifier: {err}") from err
        return self._normalize_dps(status["dps"])

    async def async_set_dp(self, dp: str, value: Any) -> None:
        try:
            async with self._io_lock:
                status = await self.hass.async_add_executor_job(
                    self.client.set_dp, dp, value
                )
        except (PhilipsHumidifierConnectionError, OSError, TimeoutError) as err:
            raise HomeAssistantError from err

        updated = dict(self.data or {})
        updated.update(self._normalize_dps(status.get("dps", {})))
        self.async_set_updated_data(updated)
        await self.async_request_refresh()
