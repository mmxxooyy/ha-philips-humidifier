from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import (
    SwitchEntity,
    SwitchEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DP_CHILD_LOCK,
    DP_CONTINUOUS_MONITOR,
    DP_FILTER_DRY,
    DP_SOUND,
    DOMAIN,
)
from .coordinator import PhilipsHumidifierCoordinator
from .entity import PhilipsHumidifierEntity


@dataclass(frozen=True, kw_only=True)
class PhilipsSwitchDescription(SwitchEntityDescription):
    dp: str
    on_value: Any = True
    off_value: Any = False


SWITCHES: tuple[PhilipsSwitchDescription, ...] = (
    PhilipsSwitchDescription(
        key="child_lock",
        translation_key="child_lock",
        dp=DP_CHILD_LOCK,
        icon="mdi:lock",
        entity_category=EntityCategory.CONFIG,
    ),
    PhilipsSwitchDescription(
        key="sound",
        translation_key="sound",
        dp=DP_SOUND,
        icon="mdi:volume-high",
        entity_category=EntityCategory.CONFIG,
    ),
    PhilipsSwitchDescription(
        key="continuous_monitoring",
        translation_key="continuous_monitoring",
        dp=DP_CONTINUOUS_MONITOR,
        icon="mdi:shield-check",
        entity_category=EntityCategory.CONFIG,
    ),
    PhilipsSwitchDescription(
        key="filter_dry",
        translation_key="filter_dry",
        dp=DP_FILTER_DRY,
        icon="mdi:weather-windy",
        entity_category=EntityCategory.CONFIG,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        PhilipsHumidifierSwitch(coordinator, description)
        for description in SWITCHES
    )


class PhilipsHumidifierSwitch(PhilipsHumidifierEntity, SwitchEntity):
    entity_description: PhilipsSwitchDescription

    def __init__(
        self,
        coordinator: PhilipsHumidifierCoordinator,
        description: PhilipsSwitchDescription,
    ) -> None:
        super().__init__(coordinator, description.key, None)
        self.entity_description = description
        self._attr_translation_key = description.translation_key
        self._attr_icon = description.icon
        self._attr_entity_category = description.entity_category
        self._attr_entity_registry_enabled_default = (
            description.entity_registry_enabled_default
        )

    @property
    def is_on(self) -> bool:
        return self.as_bool(self.entity_description.dp)

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_dp(
            self.entity_description.dp,
            self.entity_description.on_value,
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_dp(
            self.entity_description.dp,
            self.entity_description.off_value,
        )
