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
        OverseerrSearchText(entry, entry_data),
    ]

    async_add_entities(texts)


class OverseerrSearchText(TextEntity):
    """Text input for search queries."""

    _attr_name = "Search Query"
    _attr_icon = "mdi:magnify"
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
        self._attr_unique_id = f"{entry.entry_id}_search_query"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }
        # Initialize with empty value in entry_data
        if "search_query" not in self._entry_data:
            self._entry_data["search_query"] = ""

    @property
    def native_value(self) -> str:
        """Return the current value."""
        return self._entry_data.get("search_query", "")

    async def async_set_value(self, value: str) -> None:
        """Set the text value."""
        self._entry_data["search_query"] = value
        self.async_write_ha_state()

