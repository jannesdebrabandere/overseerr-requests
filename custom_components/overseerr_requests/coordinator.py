"""Data coordinator for Overseerr."""
from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import OverseerrApiClient, OverseerrApiError
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class OverseerrDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Class to manage fetching Overseerr data."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: OverseerrApiClient,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        self.client = client
        self.search_cache: dict[str, Any] = {}

    async def _async_update_data(self) -> dict[str, Any]:
        """Update data via library."""
        try:
            # Test connection
            if not await self.client.test_connection():
                raise UpdateFailed("Failed to connect to Overseerr")
            
            return {"status": "connected"}
        except OverseerrApiError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err

