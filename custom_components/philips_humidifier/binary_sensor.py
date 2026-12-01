from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DP_WATER_SHORTAGE, DOMAIN
from .coordinator import PhilipsHumidifierCoordinator
from .entity import PhilipsHumidifierEntity


@dataclass(frozen=True, kw_only=True)
class PhilipsBinarySensorDescription(BinarySensorEntityDescription):
    dp: str


BINARY_SENSORS: tuple[PhilipsBinarySensorDescription, ...] = (
    PhilipsBinarySensorDescription(
        key="water_shortage",
        translation_key="water_shortage",
        dp=DP_WATER_SHORTAGE,
        device_class=BinarySensorDeviceClass.PROBLEM,
        icon="mdi:water-alert",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        PhilipsHumidifierBinarySensor(coordinator, description)
        for description in BINARY_SENSORS
    )


class PhilipsHumidifierBinarySensor(
    PhilipsHumidifierEntity, BinarySensorEntity
):
    entity_description: PhilipsBinarySensorDescription

    def __init__(
        self,
        coordinator: PhilipsHumidifierCoordinator,
        description: PhilipsBinarySensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key, None)
        self.entity_description = description
        self._attr_translation_key = description.translation_key

    @property
    def is_on(self) -> bool | None:
        value = self._water_shortage_minutes
        return value > 0 if value is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"dry_minutes": self._water_shortage_minutes}

    @property
    def _water_shortage_minutes(self) -> int | None:
        try:
            return int(float(self.dps.get(self.entity_description.dp)))
        except (TypeError, ValueError):
            return None
