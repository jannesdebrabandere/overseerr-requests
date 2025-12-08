# Overseerr Requests - Setup Guide

## What Was Built

A complete custom Home Assistant integration for Overseerr with:

✅ Search functionality for movies and TV shows  
✅ Two-step request flow (search → confirm)  
✅ Season selection for TV shows  
✅ Voice command support via Home Assistant Assist  
✅ Service calls for automation integration  
✅ Smart caching of search results  
✅ User management with default user configuration  
✅ HACS compatibility  

## Project Structure

```
overseerr-component/
├── custom_components/
│   └── overseerr_requests/
│       ├── __init__.py              # Main component with service handlers
│       ├── manifest.json            # Component metadata
│       ├── const.py                 # Constants and configuration
│       ├── api.py                   # Overseerr API client
│       ├── coordinator.py           # Data update coordinator
│       ├── config_flow.py           # UI configuration flow
│       ├── conversation.py          # Voice command intents
│       ├── services.yaml            # Service definitions
│       ├── strings.json             # UI strings
│       ├── translations/
│       │   └── en.json              # English translations
│       └── intent_sentences/
│           └── en.yaml              # Voice command patterns
├── hacs.json                        # HACS metadata
├── README.md                        # Full documentation
├── info.md                          # Short description for HACS
├── LICENSE                          # MIT license
└── .gitignore                       # Git ignore rules

```

## Installation Options

### Option 1: Local Development (Recommended for Testing)

1. Copy the `custom_components/overseerr_requests` folder to your Home Assistant's `config/custom_components/` directory
2. Restart Home Assistant
3. Go to Settings → Devices & Services → Add Integration
4. Search for "Overseerr Requests" and configure

### Option 2: HACS (For Distribution)

1. Create a GitHub repository with this code
2. Update the `documentation` URL in `manifest.json` to your repo URL
3. Update the `README.md` with your repository information
4. Push to GitHub
5. Add to HACS as a custom repository

## Configuration Steps

1. **Get Your Overseerr API Key**
   - Open Overseerr web interface
   - Go to Settings → General
   - Find and copy your API Key

2. **Configure Integration**
   - In Home Assistant: Settings → Devices & Services → Add Integration
   - Search "Overseerr Requests"
   - Enter:
     - Overseerr URL: `http://your-overseerr:5055`
     - API Key: (paste your key)
   - Select default user for requests

## Usage Examples

### Service Calls

**Search:**
```yaml
service: overseerr_requests.search
data:
  query: "Inception"
```

**Request Movie:**
```yaml
service: overseerr_requests.request_movie
data:
  result_id: "27205"  # TMDb ID
  title: "Inception"  # Optional
```

**Request TV Show:**
```yaml
service: overseerr_requests.request_tv
data:
  result_id: "1396"  # TMDb ID
  title: "Breaking Bad"  # Optional
  seasons: [1, 2, 3]  # Optional (all seasons if not specified)
```

### Voice Commands

Say to your Home Assistant:
- "Search for Inception in Overseerr"
- "Request the movie Inception"
- "Request the show Breaking Bad"
- "Request the show Game of Thrones season 1"

### Automation Example

```yaml
automation:
  - alias: "Quick Movie Request"
    trigger:
      - platform: conversation
        command:
          - "Download {title} for me"
    action:
      - service: overseerr_requests.search
        data:
          query: "{{ trigger.slots.title }}"
      # Note: You'd typically build a UI to let users select from results
      # This is simplified for demonstration
```

## Testing Workflow

1. **Test Search:**
   - Go to Developer Tools → Services
   - Select `overseerr_requests.search`
   - Enter a query like "Matrix"
   - Check the logs for results (Home Assistant logs will show TMDb IDs)

2. **Test Movie Request:**
   - Use a TMDb ID from search results
   - Call `overseerr_requests.request_movie` with that ID
   - Check Overseerr to confirm the request appeared

3. **Test TV Request:**
   - Search for a TV show
   - Call `overseerr_requests.request_tv` with the ID
   - Optionally specify seasons: `[1, 2]`
   - Verify in Overseerr

4. **Test Voice Commands:**
   - Enable Home Assistant Assist
   - Say "Request the movie Inception"
   - The integration will search and automatically request the top result

## Debugging

Enable debug logging in `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.overseerr_requests: debug
```

Check logs:
- Settings → System → Logs
- Look for `custom_components.overseerr_requests` entries

## Key Features Explained

### Two-Step Request Process

The integration uses a two-step approach:
1. **Search** - Returns results and caches them for 5 minutes
2. **Request** - Uses cached or direct TMDb ID to make the request

This prevents accidental requests and allows you to confirm the right media.

### Smart Caching

Search results are cached for 5 minutes by:
- Search query
- Individual result TMDb IDs

This allows quick requests after searching without re-querying Overseerr.

### Voice Commands vs Services

- **Voice Commands**: Automatic search + request top result (best for quick requests)
- **Services**: Manual search → review → request (best for precise control)

## API Reference

### Overseerr API Endpoints Used

- `GET /api/v1/search` - Search for media
- `GET /api/v1/tv/{id}` - Get TV show details (for seasons)
- `GET /api/v1/movie/{id}` - Get movie details
- `POST /api/v1/request` - Submit a request
- `GET /api/v1/user` - Get users list
- `GET /api/v1/status` - Check server status

## Next Steps

1. **Install** the component in your Home Assistant
2. **Configure** with your Overseerr credentials
3. **Test** the services and voice commands
4. **Build automations** that suit your workflow
5. **Share** your implementation (optional)

## Differences from Hassarr

This integration improves on Hassarr by:
- ✅ Unified component (no separate Radarr/Sonarr components needed)
- ✅ Built-in search with confirmation workflow
- ✅ Granular season selection for TV shows
- ✅ Uses official Home Assistant patterns (coordinator, config flow)
- ✅ Better UI integration
- ✅ Proper error handling and logging

## Troubleshooting

**"Cannot connect to Overseerr"**
- Check URL is accessible from Home Assistant
- Verify no firewall blocking the connection
- Test URL in browser: `http://your-overseerr:5055/api/v1/status`

**"Invalid API key"**
- Double-check the API key in Overseerr settings
- Ensure no extra spaces when copying

**"No results found"**
- Verify Overseerr can search (test in Overseerr UI)
- Check spelling of search query
- Some media might not be in TMDb database

**Voice commands not working**
- Ensure Home Assistant Assist is configured
- Check the integration is loaded: Settings → Devices & Services
- Try restarting Home Assistant after installation

## Contributing

If you'd like to contribute:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

