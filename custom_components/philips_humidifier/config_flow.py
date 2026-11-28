from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import selector

from .client import PhilipsHumidifierClient, PhilipsHumidifierConnectionError
from .const import (
    CONF_DEVICE_ID,
    CONF_LOCAL_KEY,
    CONF_SCAN_INTERVAL,
    DEFAULT_NAME,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)


def _user_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(
                "name", default=defaults.get("name", DEFAULT_NAME)
            ): selector.TextSelector(),
            vol.Required(
                "host", default=defaults.get("host", "")
            ): selector.TextSelector(),
            vol.Required(
                CONF_DEVICE_ID, default=defaults.get(CONF_DEVICE_ID, "")
            ): selector.TextSelector(),
            vol.Required(
                CONF_LOCAL_KEY, default=defaults.get(CONF_LOCAL_KEY, "")
            ): selector.TextSelector(
                selector.TextSelectorConfig(
                    type=selector.TextSelectorType.PASSWORD
                )
            ),
            vol.Optional(
                CONF_SCAN_INTERVAL,
                default=defaults.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_SCAN_INTERVAL,
                    max=MAX_SCAN_INTERVAL,
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
        }
    )


class PhilipsHumidifierConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            user_input["host"] = user_input["host"].strip()
            user_input[CONF_DEVICE_ID] = user_input[CONF_DEVICE_ID].strip()
            user_input[CONF_LOCAL_KEY] = user_input[CONF_LOCAL_KEY].strip()
            await self.async_set_unique_id(user_input[CONF_DEVICE_ID])
            self._abort_if_unique_id_configured()

            try:
                client = PhilipsHumidifierClient(
                    user_input["host"],
                    user_input[CONF_DEVICE_ID],
                    user_input[CONF_LOCAL_KEY],
                )
                await self.hass.async_add_executor_job(client.status)
            except PhilipsHumidifierConnectionError as err:
                _LOGGER.warning(
                    "Could not connect to %s: %s", user_input["host"], err
                )
                message = str(err).lower()
                errors["base"] = (
                    "invalid_auth"
                    if any(
                        marker in message
                        for marker in ("key", "payload", "904", "914")
                    )
                    else "cannot_connect"
                )
            except Exception:
                _LOGGER.exception(
                    "Unexpected error while connecting to %s", user_input["host"]
                )
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=user_input["name"],
                    data=user_input,
                )

        schema_defaults = (
            {**user_input, CONF_LOCAL_KEY: ""} if user_input else None
        )
        return self.async_show_form(
            step_id="user",
            data_schema=_user_schema(schema_defaults),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: ConfigEntry,
    ) -> "PhilipsHumidifierOptionsFlow":
        return PhilipsHumidifierOptionsFlow()


class PhilipsHumidifierOptionsFlow(OptionsFlow):
    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL, default=current
                    ): selector.NumberSelector(
                        selector.NumberSelectorConfig(
                            min=MIN_SCAN_INTERVAL,
                            max=MAX_SCAN_INTERVAL,
                            mode=selector.NumberSelectorMode.BOX,
                        )
                    )
                }
            ),
        )
