"""API client for Overseerr."""
from __future__ import annotations

import asyncio
from typing import Any
import logging
from urllib.parse import quote

import aiohttp
import async_timeout

from .const import (
    API_BASE,
    DEFAULT_TIMEOUT,
    ENDPOINT_MOVIE,
    ENDPOINT_REQUEST,
    ENDPOINT_SEARCH,
    ENDPOINT_STATUS,
    ENDPOINT_TV,
    ENDPOINT_USER,
    ERROR_AUTH,
    ERROR_CONNECTION,
    ERROR_INVALID_REQUEST,
    ERROR_NOT_FOUND,
    ERROR_UNKNOWN,
    MEDIA_TYPE_MOVIE,
    MEDIA_TYPE_TV,
)

_LOGGER = logging.getLogger(__name__)


class OverseerrApiError(Exception):
    """Base exception for Overseerr API errors."""


class OverseerrAuthError(OverseerrApiError):
    """Exception for authentication errors."""


class OverseerrConnectionError(OverseerrApiError):
    """Exception for connection errors."""


class OverseerrNotFoundError(OverseerrApiError):
    """Exception for not found errors."""


class OverseerrApiClient:
    """Overseerr API client."""

    def __init__(
        self,
        url: str,
        api_key: str,
        session: aiohttp.ClientSession,
    ) -> None:
        """Initialize the API client."""
        self.url = url.rstrip("/")
        self.api_key = api_key
        self.session = session

    async def _request(
        self,
        method: str,
        endpoint: str,
        data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request to the Overseerr API."""
        url = f"{self.url}{endpoint}"
        headers = {
            "X-Api-Key": self.api_key,
            "Content-Type": "application/json",
        }

        try:
            async with async_timeout.timeout(DEFAULT_TIMEOUT):
                async with self.session.request(
                    method,
                    url,
                    headers=headers,
                    json=data,
                    params=params,
                ) as response:
                    if response.status == 401:
                        raise OverseerrAuthError("Invalid API key")
                    if response.status == 404:
                        raise OverseerrNotFoundError("Resource not found")
                    if response.status >= 400:
                        error_text = await response.text()
                        _LOGGER.error("API error: %s - %s", response.status, error_text)
                        raise OverseerrApiError(f"API error: {response.status}")

                    return await response.json()

        except asyncio.TimeoutError as err:
            raise OverseerrConnectionError("Request timeout") from err
        except aiohttp.ClientError as err:
            raise OverseerrConnectionError(f"Connection error: {err}") from err

    async def test_connection(self) -> bool:
        """Test the connection to Overseerr."""
        try:
            await self._request("GET", ENDPOINT_STATUS)
            return True
        except OverseerrApiError:
            return False

    async def get_status(self) -> dict[str, Any]:
        """Get Overseerr status."""
        try:
            return await self._request("GET", ENDPOINT_STATUS)
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get status: %s", err)
            raise

    async def get_request_count(self) -> dict[str, int]:
        """Get request counts."""
        try:
            response = await self._request("GET", f"{API_BASE}/request/count")
            return {
                "total": response.get("total", 0),
                "pending": response.get("pending", 0),
                "approved": response.get("approved", 0),
                "available": response.get("available", 0),
            }
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get request count: %s", err)
            return {"total": 0, "pending": 0, "approved": 0, "available": 0}

    async def get_requests(
        self,
        take: int = 20,
        skip: int = 0,
        filter: str = "all",
    ) -> dict[str, Any]:
        """Get list of requests."""
        try:
            params = {
                "take": take,
                "skip": skip,
                "filter": filter,
            }
            response = await self._request("GET", ENDPOINT_REQUEST, params=params)
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get requests: %s", err)
            return {"results": [], "pageInfo": {}}

    async def get_request_by_id(self, request_id: int) -> dict[str, Any]:
        """Get specific request details."""
        try:
            response = await self._request("GET", f"{ENDPOINT_REQUEST}/{request_id}")
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get request ID %s: %s", request_id, err)
            raise

    async def check_media_status(
        self,
        tmdb_id: int,
        media_type: str,
    ) -> dict[str, Any]:
        """Check if media is available or requested."""
        try:
            endpoint = f"{ENDPOINT_MOVIE if media_type == MEDIA_TYPE_MOVIE else ENDPOINT_TV}/{tmdb_id}"
            response = await self._request("GET", endpoint)
            
            media_info = response.get("mediaInfo")
            if not media_info:
                return {
                    "available": False,
                    "requested": False,
                    "status": None,
                }
            
            return {
                "available": media_info.get("status") == 5,  # 5 = AVAILABLE
                "requested": media_info.get("status") in [2, 3, 4],  # PENDING, PROCESSING, PARTIALLY_AVAILABLE
                "status": media_info.get("status"),
                "requests": media_info.get("requests", []),
            }
        except OverseerrApiError as err:
            _LOGGER.error("Failed to check media status for ID %s: %s", tmdb_id, err)
            return {
                "available": False,
                "requested": False,
                "status": None,
            }

    async def get_tv_seasons_status(self, tv_id: int) -> dict[int, dict[str, Any]]:
        """Get status of TV show seasons."""
        try:
            response = await self._request("GET", f"{ENDPOINT_TV}/{tv_id}")
            seasons_status = {}
            
            for season in response.get("seasons", []):
                season_number = season.get("seasonNumber", 0)
                if season_number == 0:  # Skip specials
                    continue
                
                seasons_status[season_number] = {
                    "available": season.get("status") == 5,  # AVAILABLE
                    "requested": season.get("status") in [2, 3, 4],  # PENDING, PROCESSING, PARTIALLY_AVAILABLE
                    "status": season.get("status"),
                    "episode_count": season.get("episodeCount", 0),
                }
            
            return seasons_status
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get TV seasons status for ID %s: %s", tv_id, err)
            return {}

    async def get_users(self) -> list[dict[str, Any]]:
        """Get list of users."""
        try:
            response = await self._request("GET", ENDPOINT_USER)
            # The response should have a 'results' key with user list
            if isinstance(response, dict) and "results" in response:
                return response["results"]
            # If it's already a list, return it
            if isinstance(response, list):
                return response
            return []
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get users: %s", err)
            return []

    async def search(self, query: str) -> list[dict[str, Any]]:
        """Search for movies and TV shows."""
        try:
            # URL encode the query to handle special characters
            encoded_query = quote(query)
            response = await self._request(
                "GET",
                ENDPOINT_SEARCH,
                params={"query": encoded_query, "page": 1},
            )
            results = response.get("results", [])
            
            # Format results for easier consumption
            formatted_results = []
            for item in results:
                media_type = item.get("mediaType")
                if media_type not in [MEDIA_TYPE_MOVIE, MEDIA_TYPE_TV]:
                    continue
                    
                formatted_results.append({
                    "id": item.get("id"),
                    "tmdb_id": item.get("id"),
                    "title": item.get("title") or item.get("name"),
                    "media_type": media_type,
                    "year": self._extract_year(
                        item.get("releaseDate") or item.get("firstAirDate")
                    ),
                    "overview": item.get("overview"),
                    "poster_path": item.get("posterPath"),
                    "media_info": item.get("mediaInfo"),
                })
            
            return formatted_results
        except OverseerrApiError as err:
            _LOGGER.error("Search failed: %s", err)
            raise

    async def get_tv_details(self, tv_id: int) -> dict[str, Any]:
        """Get TV show details including seasons."""
        try:
            response = await self._request("GET", f"{ENDPOINT_TV}/{tv_id}")
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get TV details for ID %s: %s", tv_id, err)
            raise

    async def get_movie_details(self, movie_id: int) -> dict[str, Any]:
        """Get movie details."""
        try:
            response = await self._request("GET", f"{ENDPOINT_MOVIE}/{movie_id}")
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to get movie details for ID %s: %s", movie_id, err)
            raise

    async def request_movie(
        self,
        movie_id: int,
        user_id: int | None = None,
    ) -> dict[str, Any]:
        """Request a movie."""
        data: dict[str, Any] = {
            "mediaType": MEDIA_TYPE_MOVIE,
            "mediaId": movie_id,
        }
        
        if user_id is not None:
            data["userId"] = user_id

        try:
            response = await self._request("POST", ENDPOINT_REQUEST, data=data)
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request movie ID %s: %s", movie_id, err)
            raise

    async def request_tv(
        self,
        tv_id: int,
        seasons: list[int] | None = None,
        user_id: int | None = None,
    ) -> dict[str, Any]:
        """Request a TV show."""
        data: dict[str, Any] = {
            "mediaType": MEDIA_TYPE_TV,
            "mediaId": tv_id,
        }

        if user_id is not None:
            data["userId"] = user_id

        # If seasons are specified, add them to the request
        if seasons:
            data["seasons"] = seasons
        else:
            # Request all seasons - get TV details first
            tv_details = await self.get_tv_details(tv_id)
            all_seasons = [
                season["seasonNumber"]
                for season in tv_details.get("seasons", [])
                if season.get("seasonNumber", 0) > 0  # Skip season 0 (specials)
            ]
            data["seasons"] = all_seasons

        try:
            response = await self._request("POST", ENDPOINT_REQUEST, data=data)
            return response
        except OverseerrApiError as err:
            _LOGGER.error("Failed to request TV show ID %s: %s", tv_id, err)
            raise

    @staticmethod
    def _extract_year(date_string: str | None) -> str | None:
        """Extract year from date string."""
        if not date_string:
            return None
        try:
            return date_string.split("-")[0]
        except (IndexError, AttributeError):
            return None

