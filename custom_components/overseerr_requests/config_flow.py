"""Config flow for Overseerr Requests integration."""
from __future__ import annotations

import logging
from typing import Any

import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_URL, CONF_API_KEY
from homeassistant.core import HomeAssistant, callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import (
    OverseerrApiClient,
    OverseerrAuthError,
    OverseerrConnectionError,
)
from .const import (
    CONF_USER_ID,
    DOMAIN,
    ERROR_AUTH,
    ERROR_CONNECTION,
    ERROR_UNKNOWN,
)

_LOGGER = logging.getLogger(__name__)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect."""
    session = async_get_clientsession(hass)
    client = OverseerrApiClient(
        url=data[CONF_URL],
        api_key=data[CONF_API_KEY],
        session=session,
    )

    # Test connection
    if not await client.test_connection():
        raise OverseerrConnectionError("Cannot connect to Overseerr")

    # Get users for selection
    users = await client.get_users()
    
    return {"title": "Overseerr", "users": users}


class OverseerrRequestsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Overseerr Requests."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._data: dict[str, Any] = {}
        self._users: list[dict[str, Any]] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            try:
                info = await validate_input(self.hass, user_input)
                self._data = user_input
                self._users = info["users"]

                # If we have users, go to user selection
                if self._users:
                    return await self.async_step_user_select()
                
                # Otherwise, create entry without user selection
                return self.async_create_entry(
                    title=info["title"],
                    data=self._data,
                )

            except OverseerrAuthError:
                errors["base"] = ERROR_AUTH
            except OverseerrConnectionError:
                errors["base"] = ERROR_CONNECTION
            except Exception as err:  # pylint: disable=broad-except
                _LOGGER.exception("Unexpected exception: %s", err)
                errors["base"] = ERROR_UNKNOWN

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_URL): str,
                    vol.Required(CONF_API_KEY): str,
                }
            ),
            errors=errors,
        )

    async def async_step_user_select(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle user selection step."""
        if user_input is not None:
            self._data[CONF_USER_ID] = user_input[CONF_USER_ID]
            return self.async_create_entry(
                title="Overseerr",
                data=self._data,
            )

        # Create options for user selection
        user_options = {}
        for user in self._users:
            user_id = str(user.get("id"))
            display_name = user.get("displayName") or user.get("email") or f"User {user_id}"
            user_options[user_id] = display_name

        return self.async_show_form(
            step_id="user_select",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_USER_ID): vol.In(user_options),
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> OverseerrRequestsOptionsFlow:
        """Get the options flow for this handler."""
        return OverseerrRequestsOptionsFlow(config_entry)


class OverseerrRequestsOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Overseerr Requests."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry
        self._users: list[dict[str, Any]] = []

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        errors: dict[str, str] = {}

        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        # Get current configuration
        session = async_get_clientsession(self.hass)
        client = OverseerrApiClient(
            url=self.config_entry.data[CONF_URL],
            api_key=self.config_entry.data[CONF_API_KEY],
            session=session,
        )

        try:
            self._users = await client.get_users()
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Failed to get users: %s", err)
            errors["base"] = ERROR_CONNECTION

        # Create options for user selection
        user_options = {}
        for user in self._users:
            user_id = str(user.get("id"))
            display_name = user.get("displayName") or user.get("email") or f"User {user_id}"
            user_options[user_id] = display_name

        current_user = self.config_entry.data.get(
            CONF_USER_ID,
            self.config_entry.options.get(CONF_USER_ID, "")
        )

        schema = vol.Schema({})
        if user_options:
            schema = vol.Schema(
                {
                    vol.Optional(CONF_USER_ID, default=current_user): vol.In(user_options),
                }
            )

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )

