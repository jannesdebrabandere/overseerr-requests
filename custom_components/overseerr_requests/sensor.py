"""Sensor platform for Overseerr Requests."""
from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import OverseerrDataUpdateCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr sensor platform."""
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    entry_data = hass.data[DOMAIN][entry.entry_id]

    sensors = [
        OverseerrStatusSensor(coordinator, entry),
        OverseerrPendingRequestsSensor(coordinator, entry),
        OverseerrTotalRequestsSensor(coordinator, entry),
        OverseerrApprovedRequestsSensor(coordinator, entry),
        OverseerrAvailableRequestsSensor(coordinator, entry),
        OverseerrLastSearchResultSensor(entry, entry_data),
        OverseerrLastMovieRequestSensor(entry, entry_data),
        OverseerrLastTVRequestSensor(entry, entry_data),
    ]

    async_add_entities(sensors)


class OverseerrSensorBase(CoordinatorEntity, SensorEntity):
    """Base class for Overseerr sensors."""

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_has_entity_name = True
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
            "sw_version": coordinator.data.get("version", "Unknown"),
        }


class OverseerrStatusSensor(OverseerrSensorBase):
    """Sensor for Overseerr connection status."""

    _attr_name = "Status"
    _attr_icon = "mdi:server-network"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_status"

    @property
    def native_value(self) -> str:
        """Return the state of the sensor."""
        return self.coordinator.data.get("status", "unknown")

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Return extra attributes."""
        return {
            "version": self.coordinator.data.get("version", "Unknown"),
        }


class OverseerrPendingRequestsSensor(OverseerrSensorBase):
    """Sensor for pending requests count."""

    _attr_name = "Pending Requests"
    _attr_icon = "mdi:clock-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_pending_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("pending_requests", 0)


class OverseerrTotalRequestsSensor(OverseerrSensorBase):
    """Sensor for total requests count."""

    _attr_name = "Total Requests"
    _attr_icon = "mdi:sigma"
    _attr_state_class = SensorStateClass.TOTAL
    _attr_native_unit_of_measurement = "requests"
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_total_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("total_requests", 0)


class OverseerrApprovedRequestsSensor(OverseerrSensorBase):
    """Sensor for approved requests count."""

    _attr_name = "Approved Requests"
    _attr_icon = "mdi:check-circle-outline"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_approved_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("approved_requests", 0)


class OverseerrAvailableRequestsSensor(OverseerrSensorBase):
    """Sensor for available requests count."""

    _attr_name = "Available Requests"
    _attr_icon = "mdi:check-all"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "requests"

    def __init__(
        self,
        coordinator: OverseerrDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_available_requests"

    @property
    def native_value(self) -> int:
        """Return the state of the sensor."""
        return self.coordinator.data.get("available_requests", 0)


class OverseerrLastSearchResultSensor(SensorEntity):
    """Sensor for last search result."""

    _attr_name = "Last Search Result"
    _attr_icon = "mdi:movie-search"
    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_last_search_result"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }

    @property
    def native_value(self) -> str:
        """Return the state of the sensor."""
        results = self._entry_data.get("last_search_results", [])
        if not results:
            return "No results"
        
        # Return the first result title
        return results[0].get("title", "Unknown")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        results = self._entry_data.get("last_search_results", [])
        query = self._entry_data.get("last_search_query", "")
        
        if not results:
            return {
                "query": query,
                "result_count": 0,
                "results": [],
            }
        
        first_result = results[0]
        
        # Build thumbnail URL if available
        poster_path = first_result.get("poster_path")
        thumbnail = None
        if poster_path:
            thumbnail = f"https://image.tmdb.org/t/p/w500{poster_path}"
        
        attrs = {
            "query": query,
            "result_count": len(results),
            "tmdb_id": first_result.get("tmdb_id"),
            "title": first_result.get("title"),
            "media_type": first_result.get("media_type"),
            "year": first_result.get("year"),
            "overview": first_result.get("overview"),
            "poster_path": poster_path,
            "entity_picture": thumbnail,
            "results": [
                {
                    "tmdb_id": r.get("tmdb_id"),
                    "title": r.get("title"),
                    "media_type": r.get("media_type"),
                    "year": r.get("year"),
                }
                for r in results[:5]  # First 5 results
            ],
        }
        
        # Add seasons info for TV shows
        if first_result.get("media_type") == "tv" and "seasons_info" in first_result:
            seasons_info = first_result["seasons_info"]
            attrs["seasons"] = {
                str(season_num): {
                    "available": info.get("available", False),
                    "requested": info.get("requested", False),
                    "episode_count": info.get("episode_count", 0),
                }
                for season_num, info in seasons_info.items()
            }
            attrs["total_seasons"] = len(seasons_info)
        
        return attrs

    @property
    def entity_picture(self) -> str | None:
        """Return the entity picture."""
        results = self._entry_data.get("last_search_results", [])
        if not results:
            return None
        
        poster_path = results[0].get("poster_path")
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500{poster_path}"
        return None

    @callback
    def async_update_callback(self) -> None:
        """Update the sensor when search results change."""
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Register update callback."""
        await super().async_added_to_hass()
        
        # Listen for search completion events
        @callback
        def handle_search_complete(event):
            """Handle search complete event."""
            self.async_write_ha_state()
        
        self.async_on_remove(
            self.hass.bus.async_listen(
                "overseerr_search_complete",
                handle_search_complete,
            )
        )
        
        # Force initial update
        self.async_write_ha_state()


class OverseerrLastMovieRequestSensor(SensorEntity):
    """Sensor for last movie request."""

    _attr_name = "Last Movie Request"
    _attr_icon = "mdi:movie"
    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_last_movie_request"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }

    @property
    def native_value(self) -> str:
        """Return the state of the sensor."""
        request_data = self._entry_data.get("last_movie_request")
        if not request_data:
            return "No requests"
        
        return request_data.get("title", "Unknown")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        request_data = self._entry_data.get("last_movie_request")
        
        if not request_data:
            return {
                "status": None,
                "tmdb_id": None,
                "poster_url": None,
                "timestamp": None,
            }
        
        return {
            "title": request_data.get("title"),
            "tmdb_id": request_data.get("tmdb_id"),
            "media_type": request_data.get("media_type"),
            "status": request_data.get("status"),
            "poster_url": request_data.get("poster_url"),
            "entity_picture": request_data.get("poster_url"),
            "timestamp": request_data.get("timestamp"),
        }

    @property
    def entity_picture(self) -> str | None:
        """Return the entity picture."""
        request_data = self._entry_data.get("last_movie_request")
        if not request_data:
            return None
        
        return request_data.get("poster_url")

    @callback
    def async_update_callback(self) -> None:
        """Update the sensor when request data changes."""
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Register update callback."""
        await super().async_added_to_hass()
        
        # Listen for events to update
        @callback
        def handle_event(event):
            """Handle event."""
            if event.data.get("media_type") == "movie":
                self.async_write_ha_state()
        
        self.async_on_remove(
            self.hass.bus.async_listen(
                "overseerr_media_requested",
                handle_event,
            )
        )
        self.async_on_remove(
            self.hass.bus.async_listen(
                "overseerr_media_status_changed",
                handle_event,
            )
        )
        
        # Force initial update
        self.async_write_ha_state()


class OverseerrLastTVRequestSensor(SensorEntity):
    """Sensor for last TV show request."""

    _attr_name = "Last TV Request"
    _attr_icon = "mdi:television"
    _attr_has_entity_name = True

    def __init__(
        self,
        entry: ConfigEntry,
        entry_data: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        self._entry = entry
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_last_tv_request"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "Overseerr",
            "manufacturer": "Overseerr",
            "model": "Media Request Manager",
        }

    @property
    def native_value(self) -> str:
        """Return the state of the sensor."""
        request_data = self._entry_data.get("last_tv_request")
        if not request_data:
            return "No requests"
        
        return request_data.get("title", "Unknown")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra attributes."""
        request_data = self._entry_data.get("last_tv_request")
        
        if not request_data:
            return {
                "status": None,
                "tmdb_id": None,
                "poster_url": None,
                "timestamp": None,
                "seasons": [],
            }
        
        return {
            "title": request_data.get("title"),
            "tmdb_id": request_data.get("tmdb_id"),
            "media_type": request_data.get("media_type"),
            "status": request_data.get("status"),
            "poster_url": request_data.get("poster_url"),
            "entity_picture": request_data.get("poster_url"),
            "timestamp": request_data.get("timestamp"),
            "seasons": request_data.get("seasons", []),
        }

    @property
    def entity_picture(self) -> str | None:
        """Return the entity picture."""
        request_data = self._entry_data.get("last_tv_request")
        if not request_data:
            return None
        
        return request_data.get("poster_url")

    @callback
    def async_update_callback(self) -> None:
        """Update the sensor when request data changes."""
        self.async_write_ha_state()

    async def async_added_to_hass(self) -> None:
        """Register update callback."""
        await super().async_added_to_hass()
        
        # Listen for events to update
        @callback
        def handle_event(event):
            """Handle event."""
            if event.data.get("media_type") == "tv":
                self.async_write_ha_state()
        
        self.async_on_remove(
            self.hass.bus.async_listen(
                "overseerr_media_requested",
                handle_event,
            )
        )
        self.async_on_remove(
            self.hass.bus.async_listen(
                "overseerr_media_status_changed",
                handle_event,
            )
        )
        
        # Force initial update
        self.async_write_ha_state()

