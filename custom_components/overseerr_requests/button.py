"""Button platform for Overseerr Requests."""
from __future__ import annotations

import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import OverseerrApiClient, OverseerrApiError
from .const import CONF_USER_ID, DOMAIN, MEDIA_TYPE_MOVIE, MEDIA_TYPE_TV

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Overseerr button platform."""
    entry_data = hass.data[DOMAIN][entry.entry_id]

    buttons = [
        OverseerrClearCacheButton(entry, entry_data),
        OverseerrSearchButton(hass, entry, entry_data),
        OverseerrRequestMovieButton(hass, entry, entry_data),
        OverseerrRequestTVButton(hass, entry, entry_data),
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


class OverseerrSearchButton(OverseerrButtonBase):
    """Button to perform search."""

    _attr_name = "Search"
    _attr_icon = "mdi:magnify"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._hass = hass
        self._attr_unique_id = f"{entry.entry_id}_search"

    async def async_press(self) -> None:
        """Handle the button press."""
        query = self._entry_data.get("search_query", "")
        if not query:
            _LOGGER.warning("No search query entered")
            return

        client: OverseerrApiClient = self._entry_data["client"]
        
        try:
            results = await client.search(query)
            
            # Store results
            self._entry_data["last_search_results"] = results
            self._entry_data["last_search_query"] = query
            
            # Update the sensor
            self._hass.states.async_set(
                f"sensor.overseerr_last_search_result",
                len(results),
                {
                    "query": query,
                    "results": results[:10] if results else [],  # Limit to 10 results
                }
            )
            
            _LOGGER.info("Search for '%s' returned %d results", query, len(results))
            
        except OverseerrApiError as err:
            _LOGGER.error("Search failed: %s", err)


class OverseerrRequestMovieButton(OverseerrButtonBase):
    """Button to request the first movie from search results."""

    _attr_name = "Request Movie"
    _attr_icon = "mdi:movie-plus"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._hass = hass
        self._attr_unique_id = f"{entry.entry_id}_request_movie"

    async def async_press(self) -> None:
        """Handle the button press."""
        results = self._entry_data.get("last_search_results", [])
        
        # Filter to movies only
        movies = [r for r in results if r["media_type"] == MEDIA_TYPE_MOVIE]
        
        if not movies:
            _LOGGER.warning("No movies found in last search results")
            return

        movie = movies[0]
        movie_id = movie["tmdb_id"]
        title = movie["title"]
        
        client: OverseerrApiClient = self._entry_data["client"]
        config = self._entry_data["config"]
        
        # Get user ID
        user_id = config.get(CONF_USER_ID)
        if user_id:
            user_id = int(user_id)
        
        try:
            await client.request_movie(movie_id, user_id)
            _LOGGER.info("Successfully requested movie '%s' (ID: %s)", title, movie_id)
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request movie '%s': %s", title, err)


class OverseerrRequestTVButton(OverseerrButtonBase):
    """Button to request the first TV show from search results."""

    _attr_name = "Request TV Show"
    _attr_icon = "mdi:television-play"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._hass = hass
        self._attr_unique_id = f"{entry.entry_id}_request_tv"

    async def async_press(self) -> None:
        """Handle the button press."""
        results = self._entry_data.get("last_search_results", [])
        
        # Filter to TV shows only
        tv_shows = [r for r in results if r["media_type"] == MEDIA_TYPE_TV]
        
        if not tv_shows:
            _LOGGER.warning("No TV shows found in last search results")
            return

        tv_show = tv_shows[0]
        tv_id = tv_show["tmdb_id"]
        title = tv_show["title"]
        
        client: OverseerrApiClient = self._entry_data["client"]
        config = self._entry_data["config"]
        
        # Get user ID
        user_id = config.get(CONF_USER_ID)
        if user_id:
            user_id = int(user_id)
        
        try:
            # Request all seasons
            await client.request_tv(tv_id, None, user_id)
            _LOGGER.info("Successfully requested TV show '%s' (ID: %s)", title, tv_id)
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request TV show '%s': %s", title, err)

