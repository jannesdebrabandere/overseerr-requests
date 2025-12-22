# Overseerr Requests

Request movies and TV shows through Overseerr using Home Assistant services and voice commands.

## Features

- Search for movies and TV shows
- Request media with season selection for TV shows
- Voice control via Home Assistant Assist
- Two-step workflow (search → confirm → request)
- Smart caching of search results
- Default user configuration

## Quick Start

1. Configure with your Overseerr URL and API key
2. Select a default user for requests
3. Use services or voice commands to search and request media

## Voice Commands

- "Search for [movie/show] in Overseerr"
- "Request the movie [title]"
- "Request the show [title] season [number]"

## Services

- `overseerr_requests.search` - Search for media
- `overseerr_requests.request_movie` - Request a movie
- `overseerr_requests.request_tv` - Request a TV show with optional seasons

