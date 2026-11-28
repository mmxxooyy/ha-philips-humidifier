from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import HumidifierDps, PhilipsHumidifierCoordinator


class PhilipsHumidifierEntity(
    CoordinatorEntity[PhilipsHumidifierCoordinator]
):
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: PhilipsHumidifierCoordinator,
        entity_key: str,
        name: str | None = None,
    ) -> None:
        super().__init__(coordinator)
        # Leave _attr_name unset when name is None so Home Assistant resolves
        # the name from the entity translation key instead of the device name.
        if name is not None:
            self._attr_name = name
        self._attr_unique_id = f"{coordinator.device_id}_{entity_key}"

    @property
    def dps(self) -> HumidifierDps:
        return self.coordinator.data or {}

    @property
    def available(self) -> bool:
        return super().available and bool(self.dps)

    @property
    def device_info(self) -> DeviceInfo:
        entry = self.coordinator.config_entry
        return DeviceInfo(
            identifiers={(DOMAIN, self.coordinator.device_id)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name=entry.data.get("name") or entry.title,
        )

    def as_bool(self, dp: str, default: bool = False) -> bool:
        value = self.dps.get(dp, default)
        if isinstance(value, str):
            return value.lower() in {"1", "true", "on", "yes"}
        return bool(value)

    def as_float(self, dp: str) -> float | None:
        value = self.dps.get(dp)
        if value is None:
            return None
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def as_int(self, dp: str) -> int | None:
        value = self.as_float(dp)
        return round(value) if value is not None else None

    def as_text(self, dp: str) -> str | None:
        value = self.dps.get(dp)
        return str(value) if value is not None else None
