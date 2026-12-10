import { pickNewestRequest, seasonInfosFromMedia } from './model';
import type { HomeAssistant, LastRequestView, SearchItem, SeasonInfo, SeerrRequest } from './types';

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

/** Seasons for a TMDB series. Search results do not include them. */
export async function lookupTmdbSeasons(tmdbId: number, apiKey: string): Promise<SeasonInfo[]> {
  const key = apiKey.trim();
  if (!key) {
    return [];
  }
  const url = new URL(`https://api.themoviedb.org/3/tv/${tmdbId}`);
  url.searchParams.set('api_key', key);
  const response = await fetch(url, { signal: AbortSignal.timeout(8000) });
  if (!response.ok) {
    return [];
  }
  return seasonInfosFromMedia(await response.json());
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
