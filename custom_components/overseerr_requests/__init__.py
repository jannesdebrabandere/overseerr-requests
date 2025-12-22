"""The Overseerr Requests integration."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging
from typing import Any

import voluptuous as vol
from aiohttp import web

from homeassistant.components.webhook import async_register as webhook_register, async_unregister as webhook_unregister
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
    EVENT_MEDIA_REQUESTED,
    EVENT_MEDIA_STATUS_CHANGED,
    MEDIA_TYPE_MOVIE,
    MEDIA_TYPE_TV,
    SERVICE_REQUEST_MOVIE,
    SERVICE_REQUEST_TV,
    SERVICE_SEARCH,
    STATUS_APPROVED,
    STATUS_AVAILABLE,
    STATUS_DECLINED,
    STATUS_FAILED,
    STATUS_PENDING,
    STATUS_PROCESSING,
    WEBHOOK_ID,
)
from .coordinator import OverseerrDataUpdateCoordinator

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.SENSOR,
    Platform.BUTTON,
    Platform.TEXT,
    Platform.EVENT,
]


async def async_handle_webhook(
    hass: HomeAssistant, webhook_id: str, request: web.Request
) -> web.Response:
    """Handle webhook POST."""
    try:
        data = await request.json()
    except ValueError:
        _LOGGER.error("Received invalid JSON from Overseerr webhook")
        return web.Response(status=400)

    _LOGGER.info("Received Overseerr webhook for webhook_id: %s", webhook_id)
    _LOGGER.debug("Full webhook data: %s", data)

    # Extract entry_id from webhook_id (format: overseerr_requests_webhook-ENTRY_ID)
    if not webhook_id.startswith(f"{WEBHOOK_ID}-"):
        _LOGGER.error("Invalid webhook_id format: %s", webhook_id)
        return web.Response(status=400)
    
    entry_id = webhook_id[len(f"{WEBHOOK_ID}-"):]
    
    if DOMAIN not in hass.data or entry_id not in hass.data[DOMAIN]:
        _LOGGER.error("Received webhook for unknown entry_id: %s", entry_id)
        return web.Response(status=404)

    entry_data = hass.data[DOMAIN][entry_id]

    # Parse webhook data
    notification_type = data.get("notification_type", "")
    subject = data.get("subject", "")
    media = data.get("media") or {}
    request_data = data.get("request") or {}
    
    # Handle test notification
    if notification_type == "TEST_NOTIFICATION":
        _LOGGER.info("Received test notification from Overseerr - webhook is working!")
        return web.Response(status=200)
    
    media_type = media.get("media_type", "")
    tmdb_id = media.get("tmdbId")
    poster_image = media.get("image")
    
    # Map Overseerr notification types to our status values
    status_map = {
        "MEDIA_PENDING": STATUS_PENDING,
        "MEDIA_APPROVED": STATUS_APPROVED,
        "MEDIA_AUTO_APPROVED": STATUS_APPROVED,
        "MEDIA_AVAILABLE": STATUS_AVAILABLE,
        "MEDIA_DECLINED": STATUS_DECLINED,
        "MEDIA_FAILED": STATUS_FAILED,
    }
    
    status = status_map.get(notification_type, STATUS_PROCESSING)
    
    # Handle poster URL - Overseerr sends full URL, not just path
    poster_url = None
    if poster_image:
        # If it's already a full URL, use it as-is
        if poster_image.startswith("http"):
            poster_url = poster_image
        else:
            # If it's just a path, prepend the base URL
            poster_url = f"https://image.tmdb.org/t/p/w500{poster_image}"
    
    # Store the webhook data for sensors to access
    webhook_data = {
        "title": subject,
        "tmdb_id": tmdb_id,
        "media_type": media_type,
        "status": status,
        "poster_url": poster_url,
        "timestamp": datetime.now().timestamp(),
        "notification_type": notification_type,
        "seasons": request_data.get("seasons", []),
    }
    
    # Store in appropriate cache based on media type
    if media_type == "movie":
        entry_data["last_movie_request"] = webhook_data
        _LOGGER.info("Updated last_movie_request: %s (status: %s)", subject, status)
    elif media_type == "tv":
        entry_data["last_tv_request"] = webhook_data
        _LOGGER.info("Updated last_tv_request: %s (status: %s)", subject, status)
    else:
        _LOGGER.warning("Unknown media_type from webhook: %s", media_type)
    
    # Fire Home Assistant event
    hass.bus.async_fire(
        EVENT_MEDIA_STATUS_CHANGED,
        {
            "media_type": media_type,
            "title": subject,
            "tmdb_id": tmdb_id,
            "status": status,
            "poster_url": poster_url,
            "notification_type": notification_type,
        },
    )
    
    _LOGGER.info(
        "Processed webhook: %s - %s (%s) - Fired event: %s",
        notification_type,
        subject,
        status,
        EVENT_MEDIA_STATUS_CHANGED,
    )
    
    return web.Response(status=200)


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
        "last_movie_request": None,
        "last_tv_request": None,
        "last_search_results": [],
        "last_search_query": "",
    }

    # Register webhook
    webhook_id = f"{WEBHOOK_ID}-{entry.entry_id}"
    webhook_register(
        hass,
        DOMAIN,
        "Overseerr",
        webhook_id,
        async_handle_webhook,
    )
    
    # Store webhook_id for cleanup
    hass.data[DOMAIN][entry.entry_id]["webhook_id"] = webhook_id
    
    # Get base URL - prefer external URL, fallback to internal URL or construct from internal URL
    base_url = hass.config.external_url or hass.config.internal_url
    if not base_url:
        # Fallback: construct URL from network configuration
        base_url = f"http://{hass.config.api.host}:{hass.config.api.port}"
    
    webhook_url = f"{base_url}/api/webhook/{webhook_id}"
    _LOGGER.info(
        "Registered Overseerr webhook at: %s",
        webhook_url,
    )
    _LOGGER.info(
        "Configure this URL in Overseerr: Settings → Notifications → Webhook"
    )

    # Set up platforms
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Register services
    await _async_setup_services(hass, entry)
    
    # Set up conversation intents (not an entity platform, so call directly)
    from . import conversation
    await conversation.async_setup_entry(hass, entry)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    # Unload platforms if any
    unload_ok = True
    if PLATFORMS:
        unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        # Unregister webhook
        webhook_id = hass.data[DOMAIN][entry.entry_id].get("webhook_id")
        if webhook_id:
            webhook_unregister(hass, webhook_id)
            _LOGGER.info("Unregistered webhook: %s", webhook_id)
        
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
            
            # Store for last search result sensor
            entry_data["last_search_results"] = results
            entry_data["last_search_query"] = query
            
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
            
            # Get poster from cache if available
            poster_url = None
            result_key = f"result_{movie_id}"
            cached_result = _get_cached_item(entry_data, result_key)
            if cached_result and cached_result.get("poster_path"):
                poster_url = f"https://image.tmdb.org/t/p/w500{cached_result['poster_path']}"
            
            # Store the request data
            request_data = {
                "title": title,
                "tmdb_id": movie_id,
                "media_type": MEDIA_TYPE_MOVIE,
                "status": STATUS_PENDING,
                "poster_url": poster_url,
                "timestamp": datetime.now().timestamp(),
            }
            entry_data["last_movie_request"] = request_data
            
            # Fire event
            hass.bus.async_fire(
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
            
            # Get poster from cache if available
            poster_url = None
            result_key = f"result_{tv_id}"
            cached_result = _get_cached_item(entry_data, result_key)
            if cached_result and cached_result.get("poster_path"):
                poster_url = f"https://image.tmdb.org/t/p/w500{cached_result['poster_path']}"
            
            # Store the request data
            request_data = {
                "title": title,
                "tmdb_id": tv_id,
                "media_type": MEDIA_TYPE_TV,
                "status": STATUS_PENDING,
                "poster_url": poster_url,
                "timestamp": datetime.now().timestamp(),
                "seasons": seasons or [],
            }
            entry_data["last_tv_request"] = request_data
            
            # Fire event
            hass.bus.async_fire(
                EVENT_MEDIA_REQUESTED,
                {
                    "media_type": MEDIA_TYPE_TV,
                    "title": title,
                    "tmdb_id": tv_id,
                    "poster_url": poster_url,
                    "seasons": seasons or [],
                },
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

