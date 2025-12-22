"""Event platform for Overseerr Requests."""
from __future__ import annotations

from datetime import datetime
import logging
from typing import Any

from homeassistant.components.event import EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, EVENT_MEDIA_REQUESTED, EVENT_MEDIA_STATUS_CHANGED

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr event platform."""
    entry_data = hass.data[DOMAIN][entry.entry_id]

    events = [
        OverseerrMediaRequestedEvent(entry, entry_data),
        OverseerrMediaStatusChangedEvent(entry, entry_data),
    ]

    async_add_entities(events)


class OverseerrEventBase(EventEntity):
    """Base class for Overseerr events."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the event."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }

    async def async_added_to_hass(self) -> None:
        """Register event listeners."""
        await super().async_added_to_hass()
        
        @callback
        def handle_event(event):
            """Handle the event."""
            _LOGGER.info(
                "Event entity %s received event %s with data: %s",
                self.entity_id,
                event.event_type,
                event.data,
            )
            # Map the event data to a simplified event type
            event_type = self._map_event_type(event.data)
            _LOGGER.info("Mapped event type: %s", event_type)
            if event_type:
                _LOGGER.info("Triggering event entity with type: %s", event_type)
                self._trigger_event(event_type, event.data)
                self.async_write_ha_state()
            else:
                _LOGGER.warning("Event type mapping returned None for data: %s", event.data)
        
        # Subscribe to the specific event type
        self.async_on_remove(
            self.hass.bus.async_listen(
                self._event_type,
                handle_event,
            )
        )
        _LOGGER.info("Event entity %s registered listener for: %s", self.entity_id, self._event_type)
    
    def _map_event_type(self, event_data: dict) -> str | None:
        """Map event data to event type."""
        # Override in subclasses
        return None


class OverseerrMediaRequestedEvent(OverseerrEventBase):
    """Event for when media is requested."""

    _attr_name = "Media Requested"
    _attr_icon = "mdi:plus-circle"
    _event_type = EVENT_MEDIA_REQUESTED

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the event."""
        super().__init__(entry, entry_data)
        self._attr_unique_id = f"{entry.entry_id}_media_requested"
        self._attr_event_types = ["movie_requested", "tv_requested"]
    
    def _map_event_type(self, event_data: dict) -> str | None:
        """Map event data to event type."""
        media_type = event_data.get("media_type")
        _LOGGER.debug("Mapping media_type %s for Media Requested event", media_type)
        if media_type == "movie":
            return "movie_requested"
        elif media_type == "tv":
            return "tv_requested"
        _LOGGER.warning("Unknown media_type for Media Requested: %s", media_type)
        return None


class OverseerrMediaStatusChangedEvent(OverseerrEventBase):
    """Event for when media status changes."""

    _attr_name = "Media Status Changed"
    _attr_icon = "mdi:update"
    _event_type = EVENT_MEDIA_STATUS_CHANGED

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the event."""
        super().__init__(entry, entry_data)
        self._attr_unique_id = f"{entry.entry_id}_media_status_changed"
        self._attr_event_types = [
            "pending",
            "approved",
            "declined",
            "available",
            "processing",
            "failed",
        ]
    
    def _map_event_type(self, event_data: dict) -> str | None:
        """Map event data to event type."""
        status = event_data.get("status")
        _LOGGER.debug("Mapping status %s for Media Status Changed event", status)
        if status in self._attr_event_types:
            return status
        _LOGGER.warning("Status %s not in event_types %s", status, self._attr_event_types)
        return None

