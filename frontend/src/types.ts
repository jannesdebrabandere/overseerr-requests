export interface SeerrRequestCardConfig {
  type: string;
  name?: string;
  config_entry_id: string;
  tmdb_api_key?: string;
}

export interface HomeAssistant {
  connection: {
    sendMessagePromise<T>(message: Record<string, unknown>): Promise<T>;
  };
  states: Record<string, HassEntityState>;
}

export interface HassEntityState {
  state: string;
  last_changed?: string;
  attributes: Record<string, unknown>;
}

export interface ConfigEntry {
  entry_id: string;
  title?: string;
  domain?: string;
}

export interface EntityRegistryEntry {
  entity_id: string;
  unique_id: string;
  platform: string;
}

export const MediaStatus = {
  UNKNOWN: 1,
  PENDING: 2,
  PROCESSING: 3,
  PARTIALLY_AVAILABLE: 4,
  AVAILABLE: 5,
  BLOCKLISTED: 6,
  DELETED: 7,
} as const;

export interface MediaInfo {
  status?: number;
  tmdb_id?: number | null;
  media_type?: string;
}

export interface SearchItem {
  id: number;
  media_type: 'movie' | 'tv';
  title?: string;
  name?: string;
  original_title?: string;
  original_name?: string;
  poster_path?: string | null;
  release_date?: string | null;
  first_air_date?: string | null;
  media_info?: MediaInfo | null;
}

export interface SeasonInfo {
  season_number: number;
  name?: string;
  episode_count?: number;
}

export interface RequestMediaDetails {
  id?: number;
  title?: string;
  name?: string;
  original_title?: string;
  original_name?: string;
  poster_path?: string | null;
  seasons?: SeasonInfo[];
  media_info?: MediaInfo | null;
  media_type?: string;
}

export interface SeerrRequest {
  id?: number;
  status?: number;
  created_at?: string;
  season_count?: number | null;
  media?: RequestMediaDetails;
}

export type RequestStatusLabel =
  | 'pending'
  | 'approved'
  | 'processing'
  | 'available'
  | 'declined'
  | 'failed';

export interface LastRequestView {
  title: string;
  mediaType: 'movie' | 'tv';
  posterUrl: string | null;
  status: RequestStatusLabel;
  seasonCount: number | null;
  seasons: number[] | null;
  tmdbId: number | null;
  createdAt: string | null;
}

declare global {
  interface Window {
    customCards?: Array<{
      type: string;
      name: string;
      description: string;
      preview?: boolean;
    }>;
  }
}
