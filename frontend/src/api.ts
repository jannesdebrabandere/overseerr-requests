import { pickNewestRequest } from './model';
import type { HomeAssistant, LastRequestView, SearchItem, SeerrRequest } from './types';

interface ServiceResponse<T> {
  response?: T;
}

async function callSeerr<T>(
  hass: HomeAssistant,
  service: string,
  serviceData: Record<string, unknown>,
): Promise<T> {
  const result = await hass.connection.sendMessagePromise<ServiceResponse<T>>({
    type: 'call_service',
    domain: 'overseerr',
    service,
    service_data: serviceData,
    return_response: true,
  });
  if (!result?.response) {
    throw new Error('Seerr returned no response');
  }
  return result.response;
}

export async function searchMedia(hass: HomeAssistant, configEntryId: string, query: string): Promise<SearchItem[]> {
  const response = await callSeerr<{ results?: SearchItem[] }>(hass, 'search_media', {
    config_entry_id: configEntryId,
    query,
  });
  return (response.results ?? []).filter((item) => item.media_type === 'movie' || item.media_type === 'tv');
}

export async function getRequests(hass: HomeAssistant, configEntryId: string): Promise<SeerrRequest[]> {
  const response = await callSeerr<{ requests?: SeerrRequest[] }>(hass, 'get_requests', {
    config_entry_id: configEntryId,
    sort_order: 'added',
  });
  return response.requests ?? [];
}

export async function loadLatestRequest(hass: HomeAssistant, configEntryId: string): Promise<LastRequestView | null> {
  return pickNewestRequest(await getRequests(hass, configEntryId));
}

/** Season count for a TMDB series id. Search results do not include one. */
export async function lookupSeasonCount(tmdbId: number): Promise<number | null> {
  const query = `SELECT ?seasons WHERE { ?item wdt:P4983 "${tmdbId}" . ?item wdt:P2437 ?seasons . } LIMIT 1`;
  const url = `https://query.wikidata.org/sparql?format=json&query=${encodeURIComponent(query)}`;
  const response = await fetch(url, {
    headers: { Accept: 'application/sparql-results+json' },
    signal: AbortSignal.timeout(8000),
  });
  if (!response.ok) {
    return null;
  }
  const body = (await response.json()) as {
    results?: { bindings?: Array<{ seasons?: { value?: string } }> };
  };
  const count = Number(body.results?.bindings?.[0]?.seasons?.value);
  if (!Number.isInteger(count) || count < 1 || count > 80) {
    return null;
  }
  return count;
}

export async function requestMedia(
  hass: HomeAssistant,
  configEntryId: string,
  mediaType: 'movie' | 'tv',
  mediaId: number,
  seasons?: number[],
): Promise<void> {
  const serviceData: Record<string, unknown> = {
    config_entry_id: configEntryId,
    media_type: mediaType,
    media_id: mediaId,
  };
  if (seasons && seasons.length > 0) {
    serviceData.seasons = seasons;
  }
  await callSeerr<unknown>(hass, 'request_media', serviceData);
}
