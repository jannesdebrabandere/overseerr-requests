# Overseerr Requests for Home Assistant

A custom Home Assistant integration that allows you to search for and request movies and TV shows through Overseerr using both services and voice commands.

## Seerr Request Card

`custom:seerr-request-card` is a separate Lovelace card. It uses the built-in Seerr integration (Home Assistant 2026.8 or newer) and a Seerr server. It does not use the Overseerr Requests component documented below.

The integration is named Seerr. Its actions still use the `overseerr` domain: `overseerr.search_media`, `overseerr.request_media`, and `overseerr.get_requests`.

The card searches as you type, requests a movie in one tap, and asks which seasons to request for a TV show. Under the results it shows the newest movie or series and that request’s status. Status changes that arrive on the Seerr media event update the strip while the dashboard is open.

### Install the card

1. Add the Seerr integration in Home Assistant: **Settings → Devices & services → Add integration → Seerr**.
2. Copy `dist/seerr-request-card.js` to `config/www/seerr-request-card.js`.
3. Add a dashboard resource. In **Settings → Dashboards → Resources** (or under `lovelace: resources:`):

```yaml
resources:
  - url: /local/seerr-request-card.js
    type: module
```

4. Add the card:

```yaml
type: custom:seerr-request-card
config_entry_id: 01JXXXXXXXXXXXXXXXXXXXXXXX
name: Request something
```

`config_entry_id` is the Seerr config entry. The visual editor lists your Seerr instances and selects the only one automatically. `name` is an optional heading.

Build the file from `frontend/` with `npm install`, `npm run typecheck`, and `npm run build` if you change the card source. A static preview with a mock Seerr connection is at `frontend/preview/index.html`.

The Lovelace examples under `custom_components/overseerr_requests/examples/` belong to the Overseerr Requests component, not this card.

## Overseerr Requests component

## Features

- 🔍 **Search** for movies and TV shows in Overseerr
- 🎬 **Request movies** with a simple service call or voice command
- 📺 **Request TV shows** with season selection support
- 🗣️ **Voice control** via Home Assistant Assist
- 🔄 **Two-step workflow**: Search first, then confirm and request
- 💾 **Smart caching** of search results for quick requests
- 🎯 **User management** with default user configuration
- 📊 **Sensors** for monitoring Overseerr status and request counts
- 🔘 **Buttons** for cache management and quick actions
- 📱 **Device** with all entities grouped together in the UI

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Click on "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add the URL of this repository
6. Select "Integration" as the category
7. Click "Add"
8. Search for "Overseerr Requests"
9. Click "Download"
10. Restart Home Assistant

### Manual Installation

1. Copy the `custom_components/overseerr_requests` folder to your Home Assistant's `custom_components` directory
2. Restart Home Assistant

## Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for "Overseerr Requests"
4. Enter your Overseerr server URL (e.g., `http://overseerr.local:5055`)
5. Enter your Overseerr API key (found in Overseerr under Settings → General)
6. Select a default user for requests (optional)

### Getting Your API Key

1. Open Overseerr in your browser
2. Go to **Settings** → **General**
3. Scroll to **API Key** section
4. Copy your API key

## Usage

### Entities

Once configured, the integration creates the following entities:

#### Sensors

- **Status** - Connection status to Overseerr (connected/disconnected)
- **Pending Requests** - Number of requests awaiting approval
- **Total Requests** - Total number of requests made
- **Approved Requests** - Number of approved requests
- **Available Requests** - Number of requests that are now available

#### Buttons

- **Search** - Performs search based on the query in the text input
- **Request Movie** - Requests the first movie from search results
- **Request TV Show** - Requests the first TV show from search results (all seasons)
- **Clear Search Cache** - Clears the cached search results

#### Text Input

- **Search Query** - Enter the movie or TV show title you want to search for

All entities are grouped under a single Overseerr device in Home Assistant.

### Quick Start Workflow

1. **Type** a movie/TV show name in the **Search Query** text input
2. **Press** the **Search** button
3. **View** the **Last Search Result** sensor to see what was found (with thumbnail!)
4. **Press** either **Request Movie** or **Request TV Show** button to request it

That's it! No complex service calls needed.

### Services

#### Search for Movies/TV Shows

```yaml
service: overseerr_requests.search
data:
  query: "Inception"
```

This will search Overseerr and cache the results for 5 minutes.

#### Request a Movie

```yaml
service: overseerr_requests.request_movie
data:
  result_id: "27205"  # TMDb ID from search results
  title: "Inception"  # Optional, for better logging
  user_id: "1"  # Optional, uses default if not specified
```

#### Request a TV Show

```yaml
service: overseerr_requests.request_tv
data:
  result_id: "1396"  # TMDb ID from search results
  seasons: [1, 2, 3]  # Optional, requests all seasons if not specified
  title: "Breaking Bad"  # Optional, for better logging
  user_id: "1"  # Optional, uses default if not specified
```

### Voice Commands

Once configured, you can use the following voice commands with Home Assistant Assist:

**Search:**
- "Search for Inception in Overseerr"
- "Find Breaking Bad in Overseerr"

**Request Movies:**
- "Request the movie Inception"
- "Add the movie Interstellar"
- "Download the movie The Matrix"

**Request TV Shows:**
- "Request the show Breaking Bad"
- "Add the TV show Game of Thrones season 1"
- "Download the show The Office"

### Scripts & Automations

The integration includes ready-to-use scripts and automations in the `examples/` folder. Copy them to your Home Assistant configuration!

#### Quick Request Scripts

Add these scripts to your `scripts.yaml`:

**Quick Movie Request:**
```yaml
overseerr_quick_request_movie:
  alias: "Overseerr: Quick Request Movie"
  fields:
    title:
      description: "Movie title to search for"
      required: true
  sequence:
    - service: text.set_value
      target:
        entity_id: text.overseerr_search_query
      data:
        value: "{{ title }}"
    - service: button.press
      target:
        entity_id: button.overseerr_search
    - delay:
        seconds: 2
    - service: button.press
      target:
        entity_id: button.overseerr_request_movie
```

**Quick TV Show Request:**
```yaml
overseerr_quick_request_tv:
  alias: "Overseerr: Quick Request TV Show"
  fields:
    title:
      description: "TV show title to search for"
      required: true
  sequence:
    - service: text.set_value
      target:
        entity_id: text.overseerr_search_query
      data:
        value: "{{ title }}"
    - service: button.press
      target:
        entity_id: button.overseerr_search
    - delay:
        seconds: 2
    - service: button.press
      target:
        entity_id: button.overseerr_request_tv
```

Now you can call: `script.overseerr_quick_request_movie` with `title: "Inception"`

#### Voice Command Automations

**Request Movie via Voice:**
```yaml
- alias: "Overseerr: Voice Request Movie"
  trigger:
    - platform: conversation
      command:
        - "Download movie {title}"
        - "Request movie {title}"
  action:
    - service: script.overseerr_quick_request_movie
      data:
        title: "{{ trigger.slots.title }}"
```

**Request TV via Voice:**
```yaml
- alias: "Overseerr: Voice Request TV"
  trigger:
    - platform: conversation
      command:
        - "Download show {title}"
        - "Request show {title}"
  action:
    - service: script.overseerr_quick_request_tv
      data:
        title: "{{ trigger.slots.title }}"
```

More examples available in the `examples/` directory!

### Automations

#### Example: Search and Request via Automation

```yaml
automation:
  - alias: "Request Movie from Voice"
    trigger:
      - platform: conversation
        command:
          - "Download {title} for me"
    action:
      # First, search for the movie
      - service: overseerr_requests.search
        data:
          query: "{{ trigger.slots.title }}"
      # Wait a moment for search to complete
      - delay:
          seconds: 2
      # Then request (you'd need to parse results, this is simplified)
      - service: overseerr_requests.request_movie
        data:
          result_id: "{{ ... }}"  # Extract from search results
          title: "{{ trigger.slots.title }}"
```

#### Example: Scheduled Movie Request

```yaml
automation:
  - alias: "Request Weekly Movie"
    trigger:
      - platform: time
        at: "20:00:00"
    condition:
      - condition: time
        weekday:
          - fri
    action:
      - service: overseerr_requests.search
        data:
          query: "Top Gun Maverick"
      - delay:
          seconds: 2
      - service: overseerr_requests.request_movie
        data:
          result_id: "361743"
```

## Workflow Examples

### Two-Step Request Process

1. **Search**: Use the search service to find what you want
2. **Review**: Check the logs or build a UI to see the results
3. **Request**: Use the request service with the TMDb ID from search results

### Voice-Activated Request

Simply say:
- "Hey Home Assistant, request the movie Inception"
- The integration will automatically search and request the top result

## Troubleshooting

### Connection Issues

- Verify your Overseerr URL is correct and accessible from Home Assistant
- Check that your API key is valid
- Ensure Overseerr is running and reachable

### No Results Found

- Check your search query spelling
- Verify Overseerr can search (test in the Overseerr UI)
- Check Home Assistant logs for detailed error messages

### Request Fails

- Ensure the media isn't already requested/available in Overseerr
- Check that your user has permission to make requests
- Verify the TMDb ID is correct

## Logs

Enable debug logging for troubleshooting:

```yaml
logger:
  default: info
  logs:
    custom_components.overseerr_requests: debug
```

## Credits

Inspired by:
- [Hassarr](https://github.com/TegridyTate/Hassarr) by TegridyTate
- The official Home Assistant Overseerr integration

## Support

For issues, feature requests, or questions:
- Open an issue on GitHub
- Check existing issues for solutions

## License

MIT License - see LICENSE file for details

