# Seerr Request Card

A Lovelace card for searching Seerr and requesting movies or specific TV seasons without leaving your dashboard.

It uses the built-in Seerr integration in Home Assistant 2026.8 or newer. The integration is named Seerr. Its actions still use the `overseerr` domain.

- Search as you type
- Tap a movie to slide out Request and Cancel
- Tap a series to slide out its seasons, plus Request and Cancel
- Show the newest movie or series and its status

## Install

1. Add the Seerr integration: **Settings → Devices & services → Add integration → Seerr**.
2. Copy `seerr-request-card.js` to `config/www/seerr-request-card.js`.
3. Add a dashboard resource under **Settings → Dashboards → Resources**:

```yaml
resources:
  - url: /local/seerr-request-card.js
    type: module
```

4. Add the card. The editor lists your Seerr instances and selects the only one automatically.

```yaml
type: custom:seerr-request-card
config_entry_id: 01JXXXXXXXXXXXXXXXXXXXXXXX
name: Request something
tmdb_api_key: YOUR_TMDB_V3_API_KEY
```

| Name | Required | Description |
| --- | --- | --- |
| `type` | yes | `custom:seerr-request-card` |
| `config_entry_id` | yes | Seerr config entry. The editor can fill this in. |
| `name` | no | Optional heading. Hidden when unset. |
| `tmdb_api_key` | no | TMDB v3 API key. Used to list a series' seasons. Create one at [themoviedb.org/settings/api](https://www.themoviedb.org/settings/api). |

## What it does

Search calls `overseerr.search_media`. Those results identify a series, but they do not include how many seasons it has. When Seerr has already returned that series on `overseerr.get_requests`, the card uses that season list. Otherwise, with a TMDB API key, it asks TMDB for `GET /3/tv/{id}` and shows a button for each season except specials. Tapping a result slides the actions out under that title. A movie shows Request and Cancel, and Request calls `overseerr.request_media`. A TV show shows the season picker and those same buttons, then calls the same action with the chosen season numbers. The result list scrolls on a phone. Leaving every season selected omits `seasons`, which asks Seerr for all of them.

Titles that are already available, pending, processing, or blocked show that status instead of a request button.

The strip under the results is the newest movie or series from `overseerr.get_requests`. While the dashboard is open, the Seerr media event updates that status. The Seerr integration registers its own webhook, so you do not paste a webhook URL into the card.

## Development

```bash
cd frontend
npm install
npm run typecheck
npm run build
```

The build writes `seerr-request-card.js` at the repository root. `frontend/preview/index.html` is a static preview with a mock Seerr connection.

## License

MIT
