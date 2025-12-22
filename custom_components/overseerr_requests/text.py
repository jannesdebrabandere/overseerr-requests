"""Text input platform for Overseerr Requests."""
from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr text platform."""
    entry_data = hass.data[DOMAIN][entry.entry_id]

    texts = [
        OverseerrMovieRequestText(entry, entry_data),
        OverseerrTVRequestText(entry, entry_data),
        OverseerrTVSeasonsText(entry, entry_data),
    ]

    async_add_entities(texts)


class OverseerrMovieRequestText(TextEntity):
    """Text input for movie requests."""

    _attr_name = "Movie Request"
    _attr_icon = "mdi:movie-plus"
    _attr_has_entity_name = True
    _attr_native_min = 0
    _attr_native_max = 255

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the text entity."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_movie_request"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }
        # Initialize with empty value in entry_data
        if "movie_request_query" not in self._entry_data:
            self._entry_data["movie_request_query"] = ""

    @property
    def native_value(self) -> str:
        """Return the current value."""
        return self._entry_data.get("movie_request_query", "")

    async def async_set_value(self, value: str) -> None:
        """Set the text value."""
        self._entry_data["movie_request_query"] = value
        self.async_write_ha_state()


class OverseerrTVRequestText(TextEntity):
    """Text input for TV show requests."""

    _attr_name = "TV Request"
    _attr_icon = "mdi:television-plus"
    _attr_has_entity_name = True
    _attr_native_min = 0
    _attr_native_max = 255

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the text entity."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_tv_request"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }
        # Initialize with empty value in entry_data
        if "tv_request_query" not in self._entry_data:
            self._entry_data["tv_request_query"] = ""

    @property
    def native_value(self) -> str:
        """Return the current value."""
        return self._entry_data.get("tv_request_query", "")

    async def async_set_value(self, value: str) -> None:
        """Set the text value."""
        self._entry_data["tv_request_query"] = value
        self.async_write_ha_state()


class OverseerrTVSeasonsText(TextEntity):
    """Text input for selected TV seasons (comma-separated)."""

    _attr_name = "TV Selected Seasons"
    _attr_icon = "mdi:format-list-numbered"
    _attr_has_entity_name = True
    _attr_native_min = 0
    _attr_native_max = 255

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the text entity."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_tv_selected_seasons"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }
        # Initialize with empty value in entry_data
        if "tv_selected_seasons" not in self._entry_data:
            self._entry_data["tv_selected_seasons"] = ""

    @property
    def native_value(self) -> str:
        """Return the current value."""
        return self._entry_data.get("tv_selected_seasons", "")

    async def async_set_value(self, value: str) -> None:
        """Set the text value."""
        self._entry_data["tv_selected_seasons"] = value
        self.async_write_ha_state()

