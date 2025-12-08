"""The Overseerr Requests integration."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_URL, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import homeassistant.helpers.entity_registry as er

from .api import (
    OverseerrApiClient,
    OverseerrApiError,
    OverseerrNotFoundError,
)
from .const import (
    ATTR_MEDIA_TYPE,
    ATTR_QUERY,
    ATTR_RESULT_ID,
    ATTR_SEASONS,
    ATTR_TITLE,
    ATTR_USER_ID,
    CACHE_EXPIRY_SECONDS,
    CONF_USER_ID,
    DOMAIN,
    MEDIA_TYPE_MOVIE,
    MEDIA_TYPE_TV,
    SERVICE_REQUEST_MOVIE,
    SERVICE_REQUEST_TV,
    SERVICE_SEARCH,
)
from .coordinator import OverseerrDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR, Platform.BUTTON, Platform.TEXT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Overseerr Requests from a config entry."""
    hass.data.setdefault(DOMAIN, {})

    session = async_get_clientsession(hass)
    client = OverseerrApiClient(
        url=entry.data[CONF_URL],
        api_key=entry.data[CONF_API_KEY],
        session=session,
    )

    coordinator = OverseerrDataUpdateCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()

    hass.data[DOMAIN][entry.entry_id] = {
        "coordinator": coordinator,
        "client": client,
        "config": entry.data,
        "search_cache": {},
        "cache_expiry": {},
    }

    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register services
    await _async_setup_services(hass, entry)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Unload platforms if any
    unload_ok = True
    if PLATFORMS:
        unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


async def _async_setup_services(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set up services for Overseerr Requests."""

    async def handle_search(call: ServiceCall) -> None:
        """Handle the search service."""
        query = call.data[ATTR_QUERY]
        
        # Get the first available entry (or use entry_id if multiple)
        entry_data = hass.data[DOMAIN][entry.entry_id]
        client: OverseerrApiClient = entry_data["client"]
        
        try:
            results = await client.search(query)
            
            # Cache results
            cache_key = f"search_{query}"
            entry_data["search_cache"][cache_key] = results
            entry_data["cache_expiry"][cache_key] = datetime.now() + timedelta(
                seconds=CACHE_EXPIRY_SECONDS
            )
            
            # Also cache by result ID for easy lookup
            for result in results:
                result_key = f"result_{result['tmdb_id']}"
                entry_data["search_cache"][result_key] = result
                entry_data["cache_expiry"][result_key] = datetime.now() + timedelta(
                    seconds=CACHE_EXPIRY_SECONDS
                )
            
            # Return results via service response
            _LOGGER.info(
                "Search for '%s' returned %d results",
                query,
                len(results),
            )
            
            # Format results for logging/events
            if results:
                result_summary = "\n".join(
                    f"  - {r['title']} ({r['year']}) [{r['media_type']}] ID: {r['tmdb_id']}"
                    for r in results[:5]
                )
                _LOGGER.info("Top results:\n%s", result_summary)
            
        except OverseerrApiError as err:
            _LOGGER.error("Search failed: %s", err)

    async def handle_request_movie(call: ServiceCall) -> None:
        """Handle the request movie service."""
        result_id = call.data[ATTR_RESULT_ID]
        user_id = call.data.get(ATTR_USER_ID)
        title = call.data.get(ATTR_TITLE)
        
        entry_data = hass.data[DOMAIN][entry.entry_id]
        client: OverseerrApiClient = entry_data["client"]
        
        # Use default user if not specified
        if user_id is None:
            user_id = entry.data.get(CONF_USER_ID) or entry.options.get(CONF_USER_ID)
        
        # Convert to int if needed
        try:
            movie_id = int(result_id)
            if user_id:
                user_id = int(user_id)
        except ValueError:
            _LOGGER.error("Invalid ID format: %s", result_id)
            return
        
        # Try to get title from cache if not provided
        if not title:
            result_key = f"result_{movie_id}"
            cached_result = _get_cached_item(entry_data, result_key)
            if cached_result:
                title = cached_result.get("title", f"Movie {movie_id}")
            else:
                title = f"Movie {movie_id}"
        
        try:
            response = await client.request_movie(movie_id, user_id)
            _LOGGER.info(
                "Successfully requested movie '%s' (ID: %s)",
                title,
                movie_id,
            )
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request movie '%s': %s", title, err)

    async def handle_request_tv(call: ServiceCall) -> None:
        """Handle the request TV show service."""
        result_id = call.data[ATTR_RESULT_ID]
        seasons = call.data.get(ATTR_SEASONS)
        user_id = call.data.get(ATTR_USER_ID)
        title = call.data.get(ATTR_TITLE)
        
        entry_data = hass.data[DOMAIN][entry.entry_id]
        client: OverseerrApiClient = entry_data["client"]
        
        # Use default user if not specified
        if user_id is None:
            user_id = entry.data.get(CONF_USER_ID) or entry.options.get(CONF_USER_ID)
        
        # Convert to int if needed
        try:
            tv_id = int(result_id)
            if user_id:
                user_id = int(user_id)
        except ValueError:
            _LOGGER.error("Invalid ID format: %s", result_id)
            return
        
        # Try to get title from cache if not provided
        if not title:
            result_key = f"result_{tv_id}"
            cached_result = _get_cached_item(entry_data, result_key)
            if cached_result:
                title = cached_result.get("title", f"TV Show {tv_id}")
            else:
                title = f"TV Show {tv_id}"
        
        try:
            response = await client.request_tv(tv_id, seasons, user_id)
            season_info = f"seasons {seasons}" if seasons else "all seasons"
            _LOGGER.info(
                "Successfully requested TV show '%s' (%s) (ID: %s)",
                title,
                season_info,
                tv_id,
            )
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request TV show '%s': %s", title, err)

    # Register services
    hass.services.async_register(
        DOMAIN,
        SERVICE_SEARCH,
        handle_search,
        schema=vol.Schema({vol.Required(ATTR_QUERY): cv.string}),
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_REQUEST_MOVIE,
        handle_request_movie,
        schema=vol.Schema(
            {
                vol.Required(ATTR_RESULT_ID): cv.string,
                vol.Optional(ATTR_USER_ID): cv.string,
                vol.Optional(ATTR_TITLE): cv.string,
            }
        ),
    )

    hass.services.async_register(
        DOMAIN,
        SERVICE_REQUEST_TV,
        handle_request_tv,
        schema=vol.Schema(
            {
                vol.Required(ATTR_RESULT_ID): cv.string,
                vol.Optional(ATTR_SEASONS): vol.Any(
                    cv.ensure_list,
                    [int],
                ),
                vol.Optional(ATTR_USER_ID): cv.string,
                vol.Optional(ATTR_TITLE): cv.string,
            }
        ),
    )


def _get_cached_item(
    entry_data: dict[str, Any],
    cache_key: str,
) -> dict[str, Any] | None:
    """Get item from cache if not expired."""
    if cache_key not in entry_data["search_cache"]:
        return None
    
    # Check expiry
    if cache_key in entry_data["cache_expiry"]:
        if datetime.now() > entry_data["cache_expiry"][cache_key]:
            # Expired, remove from cache
            entry_data["search_cache"].pop(cache_key, None)
            entry_data["cache_expiry"].pop(cache_key, None)
            return None
    
    return entry_data["search_cache"][cache_key]

