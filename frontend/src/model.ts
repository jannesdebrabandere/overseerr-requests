import {
  MediaStatus,
  type HassEntityState,
  type LastRequestView,
  type RequestMediaDetails,
  type RequestStatusLabel,
  type SearchItem,
  type SeasonInfo,
  type SeerrRequest,
} from './types';

const TMDB_IMAGE = 'https://image.tmdb.org/t/p/w185';

export function errorMessage(err: unknown): string {
  if (err instanceof Error && err.message) {
    return err.message;
  }
  if (typeof err === 'object' && err !== null && 'message' in err) {
    const message = (err as { message: unknown }).message;
    if (typeof message === 'string' && message.trim()) {
      return message;
    }
  }
  return 'Seerr request failed';
}

export function titleOf(item: { title?: string; name?: string; original_title?: string; original_name?: string }): string {
  return item.title || item.name || item.original_title || item.original_name || 'Untitled';
}

export function yearOf(item: SearchItem): string | null {
  const date = item.media_type === 'movie' ? item.release_date : item.first_air_date;
  if (!date) {
    return null;
  }
  return String(date).slice(0, 4) || null;
}

export function posterUrl(posterPath: string | null | undefined): string | null {
  if (!posterPath) {
    return null;
  }
  if (posterPath.startsWith('http://') || posterPath.startsWith('https://')) {
    return posterPath;
  }
  return `${TMDB_IMAGE}${posterPath}`;
}

export function statusLabel(status: RequestStatusLabel): string {
  switch (status) {
    case 'pending':
      return 'Pending';
    case 'approved':
      return 'Approved';
    case 'processing':
      return 'Processing';
    case 'available':
      return 'Available';
    case 'declined':
      return 'Declined';
    case 'failed':
      return 'Failed';
    default:
      return status;
  }
}

/** Statuses that mean the title cannot be requested again from search. */
export function blockedStatusLabel(item: SearchItem): string | null {
  switch (item.media_info?.status) {
    case MediaStatus.AVAILABLE:
      return 'Available';
    case MediaStatus.PENDING:
      return 'Pending';
    case MediaStatus.PROCESSING:
      return 'Processing';
    case MediaStatus.BLOCKLISTED:
      return 'Blocked';
    default:
      return null;
  }
}

export function opensSeasonPicker(item: SearchItem): boolean {
  return item.media_type === 'tv' && blockedStatusLabel(item) === null;
}

export function mediaTypeOf(media: RequestMediaDetails | undefined): 'movie' | 'tv' {
  const explicit = media?.media_info?.media_type ?? media?.media_type;
  if (explicit === 'tv' || explicit === 'movie') {
    return explicit;
  }
  if (media?.name && !media.title) {
    return 'tv';
  }
  if (Array.isArray(media?.seasons)) {
    return 'tv';
  }
  return 'movie';
}

export function tmdbIdOf(media: RequestMediaDetails | undefined): number | null {
  const fromInfo = media?.media_info?.tmdb_id;
  if (typeof fromInfo === 'number') {
    return fromInfo;
  }
  if (typeof media?.id === 'number') {
    return media.id;
  }
  return null;
}

function statusFromRequest(request: SeerrRequest): RequestStatusLabel {
  const requestStatus = Number(request.status);
  const mediaStatus = Number(request.media?.media_info?.status);
  if (requestStatus === 3) {
    return 'declined';
  }
  if (requestStatus === 5 || mediaStatus === MediaStatus.AVAILABLE) {
    return 'available';
  }
  if (mediaStatus === MediaStatus.PROCESSING) {
    return 'processing';
  }
  if (requestStatus === 2) {
    return 'approved';
  }
  return 'pending';
}

export function lastRequestFromRecord(request: SeerrRequest): LastRequestView | null {
  const media = request.media;
  if (!media) {
    return null;
  }
  const mediaType = mediaTypeOf(media);
  if (mediaType !== 'movie' && mediaType !== 'tv') {
    return null;
  }
  return {
    title: titleOf(media),
    mediaType,
    posterUrl: posterUrl(media.poster_path),
    status: statusFromRequest(request),
    seasonCount: typeof request.season_count === 'number' ? request.season_count : null,
    seasons: null,
    tmdbId: tmdbIdOf(media),
    createdAt: request.created_at ?? null,
  };
}

export function pickNewestRequest(requests: SeerrRequest[]): LastRequestView | null {
  const views = requests
    .map((request) => ({ request, view: lastRequestFromRecord(request) }))
    .filter((entry): entry is { request: SeerrRequest; view: LastRequestView } => entry.view !== null);
  if (views.length === 0) {
    return null;
  }
  views.sort((a, b) => String(b.view.createdAt ?? '').localeCompare(String(a.view.createdAt ?? '')));
  return views[0].view;
}

/** Rows of season numbers for the connected buttons. All sits on the last row. */
export function seasonButtonRows(seasonNumbers: number[]): number[][] {
  if (seasonNumbers.length === 0) {
    return [];
  }
  const maxPerRow = 7;
  const preferredRows = seasonNumbers.length <= maxPerRow ? 1 : seasonNumbers.length <= maxPerRow * 2 ? 2 : 3;
  const rowCount = Math.max(preferredRows, Math.ceil(seasonNumbers.length / maxPerRow));
  const size = Math.ceil(seasonNumbers.length / rowCount);
  const rows: number[][] = [];
  for (let index = 0; index < seasonNumbers.length; index += size) {
    rows.push(seasonNumbers.slice(index, index + size));
  }
  return rows;
}

const MAX_SEASON_COUNT = 80;

export function seasonInfosFromCount(count: number): SeasonInfo[] {
  if (!Number.isInteger(count) || count < 1 || count > MAX_SEASON_COUNT) {
    return [];
  }
  return Array.from({ length: count }, (_, index) => ({ season_number: index + 1 }));
}

function seasonNumberOf(season: unknown): number | null {
  if (typeof season === 'number' && Number.isInteger(season)) {
    return season;
  }
  if (!season || typeof season !== 'object') {
    return null;
  }
  const record = season as { season_number?: unknown; seasonNumber?: unknown };
  const number = Number(record.season_number ?? record.seasonNumber);
  return Number.isInteger(number) ? number : null;
}

/** Season buttons from a Seerr media object, when it already lists them. */
export function seasonInfosFromMedia(media: unknown): SeasonInfo[] {
  if (!media || typeof media !== 'object') {
    return [];
  }
  const record = media as {
    seasons?: unknown;
    number_of_seasons?: unknown;
    numberOfSeasons?: unknown;
  };
  if (Array.isArray(record.seasons)) {
    const numbers = record.seasons
      .map(seasonNumberOf)
      .filter((number): number is number => number !== null && number > 0 && number <= MAX_SEASON_COUNT);
    if (numbers.length > 0) {
      return [...new Set(numbers)].sort((a, b) => a - b).map((season_number) => ({ season_number }));
    }
  }
  const count = Number(record.number_of_seasons ?? record.numberOfSeasons);
  return Number.isInteger(count) ? seasonInfosFromCount(count) : [];
}

export function seasonsForTitle(requests: SeerrRequest[], tmdbId: number): SeasonInfo[] {
  for (const request of requests) {
    const media = request.media;
    if (!media || tmdbIdOf(media) !== tmdbId) {
      continue;
    }
    const seasons = seasonInfosFromMedia(media);
    if (seasons.length > 0) {
      return seasons;
    }
  }
  return [];
}

export function parseSeasonNumbers(value: string): number[] | null {
  const trimmed = value.trim();
  if (!trimmed) {
    return [];
  }
  const parts = trimmed.split(/[^0-9]+/).filter(Boolean);
  if (parts.length === 0) {
    return null;
  }
  const numbers = parts.map((part) => Number(part)).filter((number) => Number.isInteger(number) && number > 0);
  if (numbers.length !== parts.length) {
    return null;
  }
  return [...new Set(numbers)].sort((a, b) => a - b);
}

export function statusFromEvent(eventType: string): RequestStatusLabel | null {
  switch (eventType) {
    case 'pending':
      return 'pending';
    case 'approved':
    case 'auto_approved':
      return 'approved';
    case 'available':
      return 'available';
    case 'failed':
      return 'failed';
    case 'declined':
      return 'declined';
    default:
      return null;
  }
}

export function lastRequestFromEvent(state: HassEntityState | undefined): LastRequestView | null {
  if (!state) {
    return null;
  }
  const status = statusFromEvent(state.state);
  const media = state.attributes.media;
  if (!status || typeof media !== 'object' || media === null) {
    return null;
  }
  const record = media as { media_type?: string; tmdb_id?: number | string };
  const tmdb = Number(record.tmdb_id);
  const picture = state.attributes.entity_picture;
  const subject = state.attributes.subject;
  return {
    title: typeof subject === 'string' && subject.trim() ? subject : 'Request',
    mediaType: record.media_type === 'tv' ? 'tv' : 'movie',
    posterUrl: typeof picture === 'string' && picture ? picture : null,
    status,
    seasonCount: null,
    seasons: null,
    tmdbId: Number.isFinite(tmdb) ? tmdb : null,
    createdAt: state.last_changed ?? null,
  };
}

export function seasonSummary(request: LastRequestView): string | null {
  if (request.mediaType !== 'tv') {
    return null;
  }
  if (request.seasons && request.seasons.length > 0) {
    return `Seasons ${request.seasons.join(', ')}`;
  }
  if (request.seasons && request.seasons.length === 0) {
    return 'All seasons';
  }
  if (typeof request.seasonCount === 'number') {
    return request.seasonCount === 1 ? '1 season' : `${request.seasonCount} seasons`;
  }
  return null;
}
