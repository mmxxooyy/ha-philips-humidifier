from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field

from homeassistant.components.select import (
    SelectEntity,
    SelectEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    DP_LIGHT_BRIGHTNESS,
    DP_LIGHT_MODE,
    DP_OPERATING_MODE,
    LIGHT_AMBIENT_BREATH,
    LIGHT_AMBIENT_CALM,
    LIGHT_AMBIENT_DAWN,
    LIGHT_AMBIENT_WARM,
    LIGHT_HUMIDITY,
    LIGHT_OFF,
)
from .coordinator import PhilipsHumidifierCoordinator
from .entity import PhilipsHumidifierEntity


@dataclass(frozen=True, kw_only=True)
class PhilipsSelectDescription(SelectEntityDescription):
    """Map a Home Assistant option to a Tuya enum value."""

    dp: str
    to_dp: Mapping[str, str] = field(default_factory=dict)
    from_dp: Mapping[str, str] = field(default_factory=dict)


SELECTS: tuple[PhilipsSelectDescription, ...] = (
    PhilipsSelectDescription(
        key="operating_mode_select",
        translation_key="operating_mode",
        dp=DP_OPERATING_MODE,
        icon="mdi:weather-night",
        options=("auto", "sleep", "medium", "high"),
        to_dp={
            "auto": "Auto_mode",
            "sleep": "Sleep_mode",
            "medium": "Medium_mode",
            "high": "High_mode",
        },
        from_dp={
            "Auto_mode": "auto",
            "Sleep_mode": "sleep",
            "Medium_mode": "medium",
            "High_mode": "high",
        },
    ),
    PhilipsSelectDescription(
        key="light_mode_select",
        translation_key="light_mode",
        dp=DP_LIGHT_MODE,
        icon="mdi:lightbulb-outline",
        options=(
            "humidity",
            "warm_sunset",
            "orange_dawn",
            "clear_blue",
            "gradient",
            "off",
        ),
        to_dp={
            "humidity": LIGHT_HUMIDITY,
            "warm_sunset": LIGHT_AMBIENT_WARM,
            "orange_dawn": LIGHT_AMBIENT_DAWN,
            "clear_blue": LIGHT_AMBIENT_CALM,
            "gradient": LIGHT_AMBIENT_BREATH,
            "off": LIGHT_OFF,
        },
        from_dp={
            LIGHT_HUMIDITY: "humidity",
            LIGHT_AMBIENT_WARM: "warm_sunset",
            LIGHT_AMBIENT_DAWN: "orange_dawn",
            LIGHT_AMBIENT_CALM: "clear_blue",
            LIGHT_AMBIENT_BREATH: "gradient",
            LIGHT_OFF: "off",
        },
    ),
    PhilipsSelectDescription(
        key="light_brightness_select",
        translation_key="light_brightness",
        dp=DP_LIGHT_BRIGHTNESS,
        icon="mdi:brightness-6",
        options=("off", "low", "bright"),
        to_dp={"off": "Off", "low": "Low", "bright": "Bright"},
        from_dp={"Off": "off", "Low": "low", "Bright": "bright"},
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: PhilipsHumidifierCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        PhilipsEnumSelect(coordinator, description) for description in SELECTS
    )


class PhilipsEnumSelect(PhilipsHumidifierEntity, SelectEntity):
    entity_description: PhilipsSelectDescription

    def __init__(
        self,
        coordinator: PhilipsHumidifierCoordinator,
        description: PhilipsSelectDescription,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        self._attr_options = list(description.options)
        self._attr_translation_key = description.translation_key
        self._attr_icon = description.icon

    @property
    def current_option(self) -> str | None:
        value = self.dps.get(self.entity_description.dp)
        return self.entity_description.from_dp.get(value)

    async def async_select_option(self, option: str) -> None:
        if (
            self.entity_description.dp == DP_LIGHT_MODE
            and option != "off"
            and self.dps.get(DP_LIGHT_BRIGHTNESS) == "Off"
        ):
            # The device keeps DP 106 at Off, so the chosen light would stay
            # dark. Turn the brightness back on with the mode change.
            await self.coordinator.async_set_dp(DP_LIGHT_BRIGHTNESS, "Bright")
        await self.coordinator.async_set_dp(
            self.entity_description.dp,
            self.entity_description.to_dp[option],
        )
