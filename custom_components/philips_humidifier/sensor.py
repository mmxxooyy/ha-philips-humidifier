from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DP_CURRENT_HUMIDITY,
    DP_CURRENT_TEMPERATURE,
    DP_FILTER_LIFETIME,
    DP_FILTER_REMAINING,
    DP_OPERATING_MODE,
    DOMAIN,
)
from .coordinator import PhilipsHumidifierCoordinator
from .entity import PhilipsHumidifierEntity


@dataclass(frozen=True, kw_only=True)
class PhilipsSensorDescription(SensorEntityDescription):
    dp: str
    value_fn: Callable[[Any], float | int | str | None]


SENSORS: tuple[PhilipsSensorDescription, ...] = (
    PhilipsSensorDescription(
        key="humidity",
        translation_key="humidity",
        dp=DP_CURRENT_HUMIDITY,
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value_fn=lambda value: _to_float(value),
    ),
    PhilipsSensorDescription(
        key="temperature",
        translation_key="temperature",
        dp=DP_CURRENT_TEMPERATURE,
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        entity_registry_enabled_default=False,
        value_fn=lambda value: _to_float(value),
    ),
    PhilipsSensorDescription(
        key="filter_remaining",
        translation_key="filter_remaining",
        dp=DP_FILTER_REMAINING,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:air-filter",
        value_fn=lambda value: _to_int(value),
    ),
    PhilipsSensorDescription(
        key="filter_lifetime",
        translation_key="filter_lifetime",
        dp=DP_FILTER_LIFETIME,
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.HOURS,
        icon="mdi:timer-sand",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda value: _to_int(value),
    ),
    PhilipsSensorDescription(
        key="operating_mode",
        translation_key="operating_mode",
        dp=DP_OPERATING_MODE,
        icon="mdi:weather-night",
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value_fn=lambda value: _to_text(value),
    ),
)


def _to_float(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_int(value: Any) -> int | None:
    float_value = _to_float(value)
    return round(float_value) if float_value is not None else None


def _to_text(value: Any) -> str | None:
    return str(value) if value is not None else None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        PhilipsHumidifierSensor(coordinator, description)
        for description in SENSORS
    )


class PhilipsHumidifierSensor(PhilipsHumidifierEntity, SensorEntity):
    entity_description: PhilipsSensorDescription

    def __init__(
        self,
        coordinator: PhilipsHumidifierCoordinator,
        description: PhilipsSensorDescription,
    ) -> None:
        super().__init__(coordinator, description.key, None)
        self.entity_description = description
        self._attr_translation_key = description.translation_key

    @property
    def native_value(self) -> float | int | str | None:
        return self.entity_description.value_fn(
            self.dps.get(self.entity_description.dp)
        )
