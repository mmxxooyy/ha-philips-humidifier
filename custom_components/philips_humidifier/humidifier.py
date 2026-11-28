from __future__ import annotations

from typing import Any

from homeassistant.components.humidifier import (
    HumidifierDeviceClass,
    HumidifierEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DP_CURRENT_HUMIDITY,
    DP_FILTER_REMAINING,
    DP_MIN_HUMIDITY,
    DP_OPERATING_MODE,
    DP_POWER,
    DP_TARGET_HUMIDITY,
    DOMAIN,
)
from .coordinator import PhilipsHumidifierCoordinator
from .entity import PhilipsHumidifierEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([PhilipsHumidifier(coordinator)])


class PhilipsHumidifier(PhilipsHumidifierEntity, HumidifierEntity):
    _attr_device_class = HumidifierDeviceClass.HUMIDIFIER
    _attr_min_humidity = 20
    _attr_max_humidity = 70
    # Primary entity of the device: use the device name, not a sub-name.
    _attr_name = None

    def __init__(self, coordinator: PhilipsHumidifierCoordinator) -> None:
        super().__init__(coordinator, "humidifier")

    @property
    def is_on(self) -> bool:
        return self.as_bool(DP_POWER)

    @property
    def current_humidity(self) -> int | None:
        return self.as_int(DP_CURRENT_HUMIDITY)

    @property
    def target_humidity(self) -> int | None:
        return self.as_int(DP_TARGET_HUMIDITY)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "operating_mode": self.dps.get(DP_OPERATING_MODE),
            "filter_remaining_percent": self.dps.get(DP_FILTER_REMAINING),
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_dp(DP_POWER, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_dp(DP_POWER, False)

    async def async_set_humidity(self, humidity: int) -> None:
        await self.coordinator.async_set_dp(
            DP_TARGET_HUMIDITY,
            max(
                int(self.dps.get(DP_MIN_HUMIDITY, self.min_humidity)),
                min(int(humidity), self.max_humidity),
            ),
        )
