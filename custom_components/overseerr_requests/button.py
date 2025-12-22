"""Button platform for Overseerr Requests."""
from __future__ import annotations

from datetime import datetime
import logging

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .api import OverseerrApiClient, OverseerrApiError
from .const import (
    CONF_USER_ID,
    DOMAIN,
    EVENT_MEDIA_REQUESTED,
    MEDIA_TYPE_MOVIE,
    MEDIA_TYPE_TV,
    STATUS_PENDING,
)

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
        OverseerrSearchMovieButton(hass, entry, entry_data),
        OverseerrSearchTVButton(hass, entry, entry_data),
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


class OverseerrSearchMovieButton(OverseerrButtonBase):
    """Button to search for movies."""

    _attr_name = "Search Movie"
    _attr_icon = "mdi:movie-search"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._hass = hass
        self._attr_unique_id = f"{entry.entry_id}_search_movie"

    async def async_press(self) -> None:
        """Handle the button press."""
        query = self._entry_data.get("movie_request_query", "")
        if not query:
            _LOGGER.warning("No movie search query entered")
            return

        client: OverseerrApiClient = self._entry_data["client"]
        
        try:
            results = await client.search(query)
            
            # Filter to movies only
            movies = [r for r in results if r["media_type"] == MEDIA_TYPE_MOVIE]
            
            # Store results (both specific and general for sensor to pick up)
            self._entry_data["last_movie_search_results"] = movies
            self._entry_data["last_movie_search_query"] = query
            self._entry_data["last_search_results"] = movies
            self._entry_data["last_search_query"] = query
            
            # Fire event to update sensors
            self._hass.bus.async_fire("overseerr_search_complete", {"query": query, "count": len(movies)})
            
            _LOGGER.info("Movie search for '%s' returned %d results", query, len(movies))
            
        except OverseerrApiError as err:
            _LOGGER.error("Movie search failed: %s", err)


class OverseerrSearchTVButton(OverseerrButtonBase):
    """Button to search for TV shows."""

    _attr_name = "Search TV"
    _attr_icon = "mdi:television-search"

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        entry_data: dict,
    ) -> None:
        """Initialize the button."""
        super().__init__(entry, entry_data)
        self._hass = hass
        self._attr_unique_id = f"{entry.entry_id}_search_tv"

    async def async_press(self) -> None:
        """Handle the button press."""
        query = self._entry_data.get("tv_request_query", "")
        if not query:
            _LOGGER.warning("No TV search query entered")
            return

        client: OverseerrApiClient = self._entry_data["client"]
        
        try:
            results = await client.search(query)
            
            # Filter to TV shows only
            tv_shows = [r for r in results if r["media_type"] == MEDIA_TYPE_TV]
            
            # Fetch season details for the first TV show
            if tv_shows:
                first_show = tv_shows[0]
                tv_id = first_show["tmdb_id"]
                try:
                    seasons_status = await client.get_tv_seasons_status(tv_id)
                    first_show["seasons_info"] = seasons_status
                    _LOGGER.info("Fetched %d seasons for '%s'", len(seasons_status), first_show["title"])
                except OverseerrApiError as err:
                    _LOGGER.warning("Failed to fetch seasons for TV show: %s", err)
                    first_show["seasons_info"] = {}
            
            # Store results (both specific and general for sensor to pick up)
            self._entry_data["last_tv_search_results"] = tv_shows
            self._entry_data["last_tv_search_query"] = query
            self._entry_data["last_search_results"] = tv_shows
            self._entry_data["last_search_query"] = query
            
            # Fire event to update sensors
            self._hass.bus.async_fire("overseerr_search_complete", {"query": query, "count": len(tv_shows)})
            
            _LOGGER.info("TV search for '%s' returned %d results", query, len(tv_shows))
            
        except OverseerrApiError as err:
            _LOGGER.error("TV search failed: %s", err)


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
        # Try movie-specific search results first, then fall back to general search
        results = self._entry_data.get("last_movie_search_results", [])
        if not results:
            results = self._entry_data.get("last_search_results", [])
            # Filter to movies only
            results = [r for r in results if r["media_type"] == MEDIA_TYPE_MOVIE]
        
        if not results:
            _LOGGER.warning("No movies found in search results")
            return

        movie = results[0]
        movie_id = movie["tmdb_id"]
        title = movie["title"]
        poster_path = movie.get("poster_path")
        
        client: OverseerrApiClient = self._entry_data["client"]
        config = self._entry_data["config"]
        
        # Get user ID
        user_id = config.get(CONF_USER_ID)
        if user_id:
            user_id = int(user_id)
        
        try:
            await client.request_movie(movie_id, user_id)
            _LOGGER.info("Successfully requested movie '%s' (ID: %s)", title, movie_id)
            
            # Build poster URL
            poster_url = None
            if poster_path:
                poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            
            # Store the request data
            request_data = {
                "title": title,
                "tmdb_id": movie_id,
                "media_type": MEDIA_TYPE_MOVIE,
                "status": STATUS_PENDING,
                "poster_url": poster_url,
                "timestamp": datetime.now().timestamp(),
            }
            self._entry_data["last_movie_request"] = request_data
            
            # Fire event
            self._hass.bus.async_fire(
                EVENT_MEDIA_REQUESTED,
                {
                    "media_type": MEDIA_TYPE_MOVIE,
                    "title": title,
                    "tmdb_id": movie_id,
                    "poster_url": poster_url,
                },
            )
            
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
        # Try TV-specific search results first, then fall back to general search
        results = self._entry_data.get("last_tv_search_results", [])
        if not results:
            results = self._entry_data.get("last_search_results", [])
            # Filter to TV shows only
            results = [r for r in results if r["media_type"] == MEDIA_TYPE_TV]
        
        if not results:
            _LOGGER.warning("No TV shows found in search results")
            return

        tv_show = results[0]
        tv_id = tv_show["tmdb_id"]
        title = tv_show["title"]
        poster_path = tv_show.get("poster_path")
        
        client: OverseerrApiClient = self._entry_data["client"]
        config = self._entry_data["config"]
        
        # Get user ID
        user_id = config.get(CONF_USER_ID)
        if user_id:
            user_id = int(user_id)
        
        # Get selected seasons from text entity
        selected_seasons_str = self._entry_data.get("tv_selected_seasons", "")
        selected_seasons = []
        if selected_seasons_str:
            try:
                selected_seasons = [int(s.strip()) for s in selected_seasons_str.split(",") if s.strip()]
            except ValueError:
                _LOGGER.warning("Invalid season selection format: %s", selected_seasons_str)
                selected_seasons = []
        
        try:
            # Request selected seasons (None means all seasons)
            seasons_to_request = selected_seasons if selected_seasons else None
            await client.request_tv(tv_id, seasons_to_request, user_id)
            
            seasons_info = f"seasons {selected_seasons}" if selected_seasons else "all seasons"
            _LOGGER.info("Successfully requested TV show '%s' (ID: %s) - %s", title, tv_id, seasons_info)
            
            # Build poster URL
            poster_url = None
            if poster_path:
                poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
            
            # Store the request data
            request_data = {
                "title": title,
                "tmdb_id": tv_id,
                "media_type": MEDIA_TYPE_TV,
                "status": STATUS_PENDING,
                "poster_url": poster_url,
                "timestamp": datetime.now().timestamp(),
                "seasons": selected_seasons,
            }
            self._entry_data["last_tv_request"] = request_data
            
            # Fire event
            self._hass.bus.async_fire(
                EVENT_MEDIA_REQUESTED,
                {
                    "media_type": MEDIA_TYPE_TV,
                    "title": title,
                    "tmdb_id": tv_id,
                    "poster_url": poster_url,
                    "seasons": [],
                },
            )
            
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request TV show '%s': %s", title, err)

