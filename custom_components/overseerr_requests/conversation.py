"""Conversation support for Overseerr Requests."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components import conversation
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import intent
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .api import OverseerrApiClient, OverseerrApiError
from .const import (
    ATTR_QUERY,
    ATTR_RESULT_ID,
    ATTR_SEASONS,
    ATTR_TITLE,
    CONF_USER_ID,
    DOMAIN,
    MEDIA_TYPE_MOVIE,
    MEDIA_TYPE_TV,
)

_LOGGER = logging.getLogger(__name__)


_INTENTS_REGISTERED = False


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Set up conversation intents for this entry."""
    global _INTENTS_REGISTERED
    
    # Register intents only once globally (not per entry)
    if not _INTENTS_REGISTERED:
        intent.async_register(hass, OverseerrSearchIntent())
        intent.async_register(hass, OverseerrRequestMovieIntent())
        intent.async_register(hass, OverseerrRequestTVIntent())
        _INTENTS_REGISTERED = True
        _LOGGER.info("Registered Overseerr conversation intents")


class OverseerrSearchIntent(intent.IntentHandler):
    """Handle OverseerrSearch intent."""

    intent_type = "OverseerrSearch"
    slot_schema = {
        vol.Required("title"): cv.string,
    }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Handle the intent."""
        hass = intent_obj.hass
        slots = self.async_validate_slots(intent_obj.slots)
        query = slots["title"]["value"]
        
        _LOGGER.info("OverseerrSearch intent triggered for: %s", query)

        # Get the first available entry
        if DOMAIN not in hass.data or not hass.data[DOMAIN]:
            response = intent_obj.create_response()
            response.async_set_speech(
                "Overseerr is not configured. Please set it up first."
            )
            return response

        entry_id = list(hass.data[DOMAIN].keys())[0]
        entry_data = hass.data[DOMAIN][entry_id]
        client: OverseerrApiClient = entry_data["client"]

        try:
            results = await client.search(query)

            if not results:
                response = intent_obj.create_response()
                response.async_set_speech(f"No results found for {query}")
                return response

            # Format top 5 results
            result_text = f"Found {len(results)} results for {query}. "
            if len(results) > 5:
                result_text += "Here are the top 5:\n"
            else:
                result_text += "Here they are:\n"

            for idx, result in enumerate(results[:5], 1):
                title = result["title"]
                year = result.get("year", "")
                media_type = result["media_type"]
                year_text = f" from {year}" if year else ""
                result_text += f"{idx}. {title}{year_text} ({media_type})\n"

            response = intent_obj.create_response()
            response.async_set_speech(result_text)
            return response

        except OverseerrApiError as err:
            _LOGGER.error("Search failed: %s", err)
            response = intent_obj.create_response()
            response.async_set_speech(f"Failed to search for {query}")
            return response


class OverseerrRequestMovieIntent(intent.IntentHandler):
    """Handle OverseerrRequestMovie intent."""

    intent_type = "OverseerrRequestMovie"
    slot_schema = {
        vol.Required("title"): cv.string,
    }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Handle the intent."""
        hass = intent_obj.hass
        slots = self.async_validate_slots(intent_obj.slots)
        query = slots["title"]["value"]
        
        _LOGGER.info("OverseerrRequestMovie intent triggered for: %s", query)

        # Get the first available entry
        if DOMAIN not in hass.data or not hass.data[DOMAIN]:
            response = intent_obj.create_response()
            response.async_set_speech(
                "Overseerr is not configured. Please set it up first."
            )
            return response

        entry_id = list(hass.data[DOMAIN].keys())[0]
        entry_data = hass.data[DOMAIN][entry_id]
        client: OverseerrApiClient = entry_data["client"]
        config = entry_data["config"]

        try:
            # Search for the movie
            results = await client.search(query)

            # Filter to movies only
            movie_results = [r for r in results if r["media_type"] == MEDIA_TYPE_MOVIE]

            if not movie_results:
                response = intent_obj.create_response()
                response.async_set_speech(f"No movies found for {query}")
                return response

            # Use the first result
            movie = movie_results[0]
            movie_id = movie["tmdb_id"]
            title = movie["title"]
            year = movie.get("year", "")

            # Get user ID
            user_id = config.get(CONF_USER_ID)
            if user_id:
                user_id = int(user_id)

            # Request the movie
            await client.request_movie(movie_id, user_id)

            year_text = f" from {year}" if year else ""
            response = intent_obj.create_response()
            response.async_set_speech(
                f"Successfully requested {title}{year_text}"
            )
            return response

        except OverseerrApiError as err:
            _LOGGER.error("Failed to request movie: %s", err)
            response = intent_obj.create_response()
            response.async_set_speech(f"Failed to request {query}")
            return response


class OverseerrRequestTVIntent(intent.IntentHandler):
    """Handle OverseerrRequestTV intent."""

    intent_type = "OverseerrRequestTV"
    slot_schema = {
        vol.Required("title"): cv.string,
        vol.Optional("season"): cv.string,
    }

    async def async_handle(self, intent_obj: intent.Intent) -> intent.IntentResponse:
        """Handle the intent."""
        hass = intent_obj.hass
        slots = self.async_validate_slots(intent_obj.slots)
        query = slots["title"]["value"]
        season_str = slots.get("season", {}).get("value")
        
        _LOGGER.info("OverseerrRequestTV intent triggered for: %s (season: %s)", query, season_str)

        # Parse season
        seasons = None
        if season_str:
            try:
                seasons = [int(season_str)]
            except ValueError:
                _LOGGER.warning("Invalid season number: %s", season_str)

        # Get the first available entry
        if DOMAIN not in hass.data or not hass.data[DOMAIN]:
            response = intent_obj.create_response()
            response.async_set_speech(
                "Overseerr is not configured. Please set it up first."
            )
            return response

        entry_id = list(hass.data[DOMAIN].keys())[0]
        entry_data = hass.data[DOMAIN][entry_id]
        client: OverseerrApiClient = entry_data["client"]
        config = entry_data["config"]

        try:
            # Search for the TV show
            results = await client.search(query)

            # Filter to TV shows only
            tv_results = [r for r in results if r["media_type"] == MEDIA_TYPE_TV]

            if not tv_results:
                response = intent_obj.create_response()
                response.async_set_speech(f"No TV shows found for {query}")
                return response

            # Use the first result
            tv_show = tv_results[0]
            tv_id = tv_show["tmdb_id"]
            title = tv_show["title"]
            year = tv_show.get("year", "")

            # Get user ID
            user_id = config.get(CONF_USER_ID)
            if user_id:
                user_id = int(user_id)

            # Request the TV show
            await client.request_tv(tv_id, seasons, user_id)

            year_text = f" from {year}" if year else ""
            season_text = f" season {seasons[0]}" if seasons else " all seasons"
            response = intent_obj.create_response()
            response.async_set_speech(
                f"Successfully requested {title}{year_text}{season_text}"
            )
            return response

        except OverseerrApiError as err:
            _LOGGER.error("Failed to request TV show: %s", err)
            response = intent_obj.create_response()
            response.async_set_speech(f"Failed to request {query}")
            return response

