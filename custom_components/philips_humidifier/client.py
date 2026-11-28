from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import tinytuya

from .const import TUYA_PROTOCOL_VERSION


class PhilipsHumidifierError(Exception):
    """Base error for the local Tuya connection."""


class PhilipsHumidifierConnectionError(PhilipsHumidifierError):
    """Raised when the device cannot be reached."""


@dataclass(slots=True)
class PhilipsHumidifierClient:
    host: str
    device_id: str
    local_key: str

    def _device(self) -> tinytuya.Device:
        return tinytuya.Device(
            self.device_id,
            self.host,
            self.local_key,
            version=TUYA_PROTOCOL_VERSION,
            connection_timeout=5,
            persist=False,
        )

    @staticmethod
    def _checked_status(device: tinytuya.Device) -> dict[str, Any]:
        status = device.status()
        if not isinstance(status, dict):
            raise PhilipsHumidifierConnectionError(
                getattr(device, "last_error", None) or "No status returned"
            )
        if error := status.get("Error"):
            code = status.get("Err")
            raise PhilipsHumidifierConnectionError(
                f"{error} ({code})" if code is not None else str(error)
            )
        if not isinstance(status.get("dps"), dict):
            raise PhilipsHumidifierConnectionError("Tuya response has no DPS object")
        return status

    def status(self) -> dict[str, Any]:
        device = self._device()
        try:
            return self._checked_status(device)
        finally:
            device.close()

    def set_dp(self, dp: str, value: Any) -> dict[str, Any]:
        device = self._device()
        try:
            result = device.set_value(int(dp), value)
            if not isinstance(result, dict) or result.get("Error"):
                if isinstance(result, dict):
                    detail = result.get("Error")
                    if result.get("Err") is not None:
                        detail = f"{detail} ({result['Err']})"
                else:
                    detail = result
                raise PhilipsHumidifierConnectionError(str(detail))

            time.sleep(0.6)
            status = device.status()
            return status if isinstance(status, dict) else {"dps": {}}
        finally:
            device.close()
