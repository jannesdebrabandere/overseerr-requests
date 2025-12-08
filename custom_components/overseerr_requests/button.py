"""Button platform for Overseerr Requests."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr button platform."""
    entry_data = hass.data[DOMAIN][entry.entry_id]

    buttons = [
        OverseerrClearCacheButton(entry, entry_data),
    ]

    async_add_entities(buttons)


class OverseerrButtonBase(ButtonEntity):
    """Base class for Overseerr buttons."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }


class OverseerrClearCacheButton(OverseerrButtonBase):
    """Button to clear search cache."""

    _attr_name = "Clear Search Cache"
    _attr_icon = "mdi:delete-sweep"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._attr_unique_id = f"{entry.entry_id}_clear_cache"

    async def async_press(self) -> None:
        """Handle the button press."""
        # Clear search cache
        self._entry_data["search_cache"].clear()
        self._entry_data["cache_expiry"].clear()

