import { LitElement, css, html, type PropertyValues, type TemplateResult } from 'lit';
import { customElement, property, state } from 'lit/decorators.js';

import { getRequests, lookupTmdbSeasons, requestMedia, searchMedia } from './api';
import './editor';
import {
  blockedStatusLabel,
  errorMessage,
  lastRequestFromEvent,
  parseSeasonNumbers,
  pickNewestRequest,
  posterUrl,
  seasonInfosFromMedia,
  seasonSummary,
  seasonsForTitle,
  statusLabel,
  titleOf,
  yearOf,
} from './model';
import type {
  ConfigEntry,
  EntityRegistryEntry,
  HomeAssistant,
  LastRequestView,
  SearchItem,
  SeasonInfo,
  SeerrRequest,
  SeerrRequestCardConfig,
} from './types';

const SEARCH_DEBOUNCE_MS = 300;

window.customCards = window.customCards || [];
window.customCards.push({
  type: 'seerr-request-card',
  name: 'Seerr Request Card',
  description: 'Search Seerr and request movies or specific TV seasons.',
  preview: true,
});

@customElement('seerr-request-card')
export class SeerrRequestCard extends LitElement {
  public static async getConfigElement(): Promise<HTMLElement> {
    return document.createElement('seerr-request-card-editor');
  }

  public static async getStubConfig(hass: HomeAssistant): Promise<SeerrRequestCardConfig> {
    try {
      const entries = await hass.connection.sendMessagePromise<ConfigEntry[]>({
        type: 'config_entries/get',
        domain: 'overseerr',
      });
      return {
        type: 'custom:seerr-request-card',
        config_entry_id: entries.length === 1 ? entries[0].entry_id : '',
      };
    } catch {
      return { type: 'custom:seerr-request-card', config_entry_id: '' };
    }
  }

  public getCardSize(): number {
    return 4 + this._results.length;
  }

  // Home Assistant reassigns this same object on every state change.
  @property({ attribute: false, hasChanged: () => true }) public hass!: HomeAssistant;

  @state() private config!: SeerrRequestCardConfig;

  @state() private _query = '';

  @state() private _results: SearchItem[] = [];

  @state() private _loading = false;

  @state() private _error: string | null = null;

  @state() private _latestError: string | null = null;

  @state() private _requestingId: number | null = null;

  @state() private _requestedIds = new Set<number>();

  @state() private _requests: SeerrRequest[] = [];

  @state() private _lastRequest: LastRequestView | null = null;

  @state() private _picker: SearchItem | null = null;

  @state() private _knownSeasons: SeasonInfo[] = [];

  @state() private _selectedSeasons = new Set<number>();

  @state() private _allSeasons = true;

  @state() private _seasonText = '';

  @state() private _pickerError: string | null = null;

  @state() private _seasonsLoading = false;

  private _searchTimer?: ReturnType<typeof setTimeout>;

  private _searchToken = 0;

  private _loadedEntry: string | null = null;

  private _eventEntityId: string | null = null;

  private _eventBaseline: string | null = null;

  private _seasonLookup = 0;

  private readonly _lookedUpSeasons = new Map<number, SeasonInfo[]>();

  public setConfig(config: SeerrRequestCardConfig): void {
    if (!config) {
      throw new Error('Seerr Request Card configuration is missing');
    }
    this.config = {
      ...config,
      type: 'custom:seerr-request-card',
      config_entry_id: config.config_entry_id ?? '',
    };
  }

  public disconnectedCallback(): void {
    super.disconnectedCallback();
    if (this._searchTimer) {
      clearTimeout(this._searchTimer);
    }
  }

  protected updated(changed: PropertyValues): void {
    const entryId = this.config?.config_entry_id;
    if (this.hass && entryId && (changed.has('hass') || changed.has('config')) && this._loadedEntry !== entryId) {
      this._loadedEntry = entryId;
      this._eventBaseline = null;
      this._eventEntityId = null;
      void this._loadLatest();
      void this._resolveEventEntity();
    }
    if (changed.has('hass')) {
      this._applyEventUpdate();
    }
    if (changed.has('_picker') && this._picker) {
      const reveal = this.renderRoot.querySelector('[data-testid="action-reveal"]');
      const scroll = () => reveal?.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      if (reveal && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        reveal.addEventListener('animationend', () => scroll(), { once: true });
      } else {
        scroll();
      }
    }
  }

  protected render(): TemplateResult {
    if (!this.config) {
      return html``;
    }
    if (!this.config.config_entry_id) {
      return html`<ha-card><div class="card">Select a Seerr instance in the card editor.</div></ha-card>`;
    }

    const searched = this._query.trim().length > 0;
    return html`
      <ha-card>
        <div class="card">
          ${this.config.name ? html`<h2 class="title">${this.config.name}</h2>` : ''}
          <input
            class="search"
            data-testid="search"
            type="search"
            placeholder="Search Seerr"
            @input=${this._onSearchInput}
          />
          ${this._loading ? html`<p class="hint" data-testid="loading">Searching…</p>` : ''}
          ${this._error ? html`<p class="error" data-testid="error">${this._error}</p>` : ''}
          ${searched && !this._loading && !this._error && this._results.length === 0
            ? html`<p class="hint" data-testid="no-results">No results for “${this._query}”.</p>`
            : ''}
          <div class="results">${this._results.map((item) => this._renderResult(item))}</div>
          ${this._renderLastRequest()}
        </div>
      </ha-card>
    `;
  }

  private _renderResult(item: SearchItem): TemplateResult {
    const blocked = blockedStatusLabel(item);
    const requested = this._requestedIds.has(item.id);
    const year = yearOf(item);
    const meta = [item.media_type === 'movie' ? 'Movie' : 'TV show', year].filter(Boolean).join(' · ');
    const badge = requested ? 'Requested' : blocked;
    const picture = posterUrl(item.poster_path);
    const open = this._picker?.id === item.id && this._picker.media_type === item.media_type;

    return html`
      <div class="result ${open ? 'open' : ''}" data-testid="result" data-id=${item.id}>
        <button
          type="button"
          class="badge"
          aria-expanded=${open ? 'true' : 'false'}
          @click=${() => void this._openResult(item)}
        >
          <div class="poster">${picture ? html`<img src=${picture} alt="" />` : html`<span>${item.media_type === 'movie' ? 'Film' : 'TV'}</span>`}</div>
          <div class="info">
            <div class="result-title">${titleOf(item)}</div>
            <div class="meta">${meta}</div>
          </div>
          ${badge ? html`<span class="status status-${badge.toLowerCase()}" data-testid="result-badge">${badge}</span>` : ''}
        </button>
        ${open
          ? html`<div class="reveal" data-testid="action-reveal"><div class="reveal-clip">${this._renderPicker()}</div></div>`
          : ''}
      </div>
    `;
  }

  private _renderPicker(): TemplateResult {
    const item = this._picker;
    if (!item) {
      return html``;
    }
    const known = this._knownSeasons.length > 0;
    const movie = item.media_type !== 'tv';
    return html`
      <section class="picker" data-testid=${movie ? 'movie-actions' : 'season-picker'}>
        ${movie
          ? ''
          : html`
              <div class="eyebrow">Seasons</div>
              ${this._seasonsLoading
                ? html`<p class="hint" data-testid="seasons-loading">Looking up seasons…</p>`
                : known
                  ? this._renderSeasonButtons()
                  : this._renderUnknownSeasons()}
            `}
        ${this._pickerError ? html`<p class="error">${this._pickerError}</p>` : ''}
        ${this._renderActionButtons(item)}
      </section>
    `;
  }

  private _renderActionButtons(item: SearchItem): TemplateResult {
    const blocked = blockedStatusLabel(item) !== null || this._requestedIds.has(item.id);
    const busy = this._requestingId === item.id;
    return html`
      <div class="picker-actions">
        <button type="button" class="ghost" data-testid="cancel-seasons" @click=${this._closePicker}>Cancel</button>
        <button
          type="button"
          data-testid="confirm-seasons"
          ?disabled=${busy || blocked || this._seasonsLoading}
          @click=${() => void this._confirmSeasons()}
        >
          ${busy ? 'Requesting…' : 'Request'}
        </button>
      </div>
    `;
  }

  private _renderSeasonButtons(): TemplateResult {
    const numbers = this._knownSeasons.map((season) => season.season_number);
    const allOn = numbers.every((season) => this._selectedSeasons.has(season));
    return html`
      <div class="season-grid" data-testid="season-buttons" role="group">
        ${numbers.map(
          (season) => html`
            <button
              type="button"
              class="seg"
              data-testid="season"
              data-season=${season}
              aria-pressed=${this._selectedSeasons.has(season) ? 'true' : 'false'}
              @click=${() => this._pressSeason(season)}
            >
              ${season}
            </button>
          `,
        )}
        <button type="button" class="seg" data-testid="select-all" aria-pressed=${allOn ? 'true' : 'false'} @click=${this._pressAll}>
          All
        </button>
      </div>
    `;
  }

  private _renderUnknownSeasons(): TemplateResult {
    return html`
      <div class="season-grid" role="group">
        <button
          type="button"
          class="seg"
          data-testid="all-seasons"
          aria-pressed=${this._allSeasons ? 'true' : 'false'}
          @click=${this._pressUnknownAll}
        >
          All
        </button>
      </div>
      <label class="manual">
        Season numbers
        <input
          data-testid="season-numbers"
          placeholder="1, 2, 4"
          .value=${this._seasonText}
          @input=${(event: Event) => {
            this._seasonText = (event.target as HTMLInputElement).value;
            if (this._seasonText.trim()) {
              this._allSeasons = false;
            }
          }}
        />
      </label>
      <p class="hint">
        ${this.config.tmdb_api_key?.trim()
          ? 'Type season numbers, or leave them empty with All selected.'
          : 'Add a TMDB API key in the card settings to list the seasons. You can still type them here.'}
      </p>
    `;
  }

  private _renderLastRequest(): TemplateResult {
    const request = this._lastRequest;
    if (!request) {
      return html`<section class="latest empty" data-testid="last-request">${this._latestError ?? 'No requests yet.'}</section>`;
    }
    const seasons = seasonSummary(request);
    return html`
      <section class="latest" data-testid="last-request">
        <div class="poster small">
          ${request.posterUrl ? html`<img src=${request.posterUrl} alt="" />` : html`<span>${request.mediaType === 'movie' ? 'Film' : 'TV'}</span>`}
        </div>
        <div class="info">
          <div class="eyebrow">Last request</div>
          <div class="result-title">${request.title}</div>
          <div class="meta">${request.mediaType === 'movie' ? 'Movie' : 'TV show'}${seasons ? ` · ${seasons}` : ''}</div>
          <span class="status status-${request.status}" data-testid="last-status">${statusLabel(request.status)}</span>
        </div>
      </section>
    `;
  }

  private _onSearchInput(event: Event): void {
    this._query = (event.target as HTMLInputElement).value;
    if (this._searchTimer) {
      clearTimeout(this._searchTimer);
    }
    this._searchTimer = setTimeout(() => void this._search(), SEARCH_DEBOUNCE_MS);
  }

  private async _search(): Promise<void> {
    const query = this._query.trim();
    const token = ++this._searchToken;
    if (!query) {
      this._results = [];
      this._error = null;
      this._loading = false;
      this._closePicker();
      return;
    }
    this._loading = true;
    this._error = null;
    try {
      const results = await searchMedia(this.hass, this.config.config_entry_id, query);
      if (token !== this._searchToken) {
        return;
      }
      this._results = results;
      this._closePickerUnlessListed(results);
    } catch (err) {
      if (token !== this._searchToken) {
        return;
      }
      this._results = [];
      this._error = errorMessage(err);
      this._closePicker();
    } finally {
      if (token === this._searchToken) {
        this._loading = false;
      }
    }
  }

  private async _loadLatest(): Promise<void> {
    const entryId = this.config.config_entry_id;
    try {
      const requests = await getRequests(this.hass, entryId);
      if (this.config.config_entry_id !== entryId) {
        return;
      }
      this._requests = requests;
      this._latestError = null;
      const newest = pickNewestRequest(requests);
      if (!newest) {
        return;
      }
      const previous = this._lastRequest;
      if (
        previous?.createdAt &&
        newest.createdAt &&
        newest.createdAt < previous.createdAt &&
        previous.tmdbId !== newest.tmdbId
      ) {
        return;
      }
      const keepSeasons = previous?.tmdbId === newest.tmdbId ? previous.seasons : null;
      this._lastRequest = { ...newest, seasons: keepSeasons };
    } catch (err) {
      this._latestError = errorMessage(err);
    }
  }

  private async _resolveEventEntity(): Promise<void> {
    const entryId = this.config.config_entry_id;
    try {
      const entries = await this.hass.connection.sendMessagePromise<EntityRegistryEntry[]>({
        type: 'config/entity_registry/list',
      });
      if (this.config.config_entry_id !== entryId) {
        return;
      }
      const match = entries.find((entry) => entry.platform === 'overseerr' && entry.unique_id === `${entryId}-media`);
      this._eventEntityId = match?.entity_id ?? null;
      this._eventBaseline = null;
      this._applyEventUpdate();
    } catch {
      this._eventEntityId = null;
    }
  }

  private _applyEventUpdate(): void {
    if (!this._eventEntityId || !this.hass) {
      return;
    }
    const state = this.hass.states[this._eventEntityId];
    if (!state) {
      return;
    }
    const stamp = `${state.last_changed ?? ''}|${state.state}`;
    if (this._eventBaseline === null) {
      this._eventBaseline = stamp;
      return;
    }
    if (stamp === this._eventBaseline) {
      return;
    }
    this._eventBaseline = stamp;
    const incoming = lastRequestFromEvent(state);
    if (!incoming) {
      return;
    }
    if (this._lastRequest && this._lastRequest.tmdbId !== null && this._lastRequest.tmdbId === incoming.tmdbId) {
      this._lastRequest = {
        ...this._lastRequest,
        title: incoming.title || this._lastRequest.title,
        posterUrl: incoming.posterUrl ?? this._lastRequest.posterUrl,
        status: incoming.status,
      };
    } else {
      this._lastRequest = incoming;
    }
  }

  private _seasonsFor(item: SearchItem): SeasonInfo[] {
    const fromRequests = seasonsForTitle(this._requests, item.id);
    if (fromRequests.length > 0) {
      return fromRequests;
    }
    const fromResult = seasonInfosFromMedia(item);
    if (fromResult.length > 0) {
      return fromResult;
    }
    return this._lookedUpSeasons.get(item.id) ?? [];
  }

  private _applyKnownSeasons(seasons: SeasonInfo[]): void {
    this._knownSeasons = seasons;
    this._selectedSeasons = new Set(seasons.map((season) => season.season_number));
    this._allSeasons = true;
  }

  private async _openResult(item: SearchItem): Promise<void> {
    const alreadyOpen = this._picker?.id === item.id && this._picker.media_type === item.media_type;
    if (alreadyOpen) {
      this._closePicker();
      return;
    }
    if (item.media_type !== 'tv') {
      this._seasonLookup += 1;
      this._picker = item;
      this._pickerError = null;
      this._seasonsLoading = false;
      this._knownSeasons = [];
      return;
    }
    const token = ++this._seasonLookup;
    const known = this._seasonsFor(item);
    this._picker = item;
    this._pickerError = null;
    this._seasonText = '';
    this._applyKnownSeasons(known);
    if (known.length > 0) {
      this._seasonsLoading = false;
      return;
    }
    const apiKey = this.config.tmdb_api_key?.trim() ?? '';
    if (!apiKey) {
      this._seasonsLoading = false;
      return;
    }
    this._seasonsLoading = true;
    try {
      const seasons = await lookupTmdbSeasons(item.id, apiKey);
      if (token !== this._seasonLookup || this._picker?.id !== item.id) {
        return;
      }
      if (seasons.length > 0) {
        this._lookedUpSeasons.set(item.id, seasons);
      }
      this._applyKnownSeasons(seasons);
    } catch {
      if (token !== this._seasonLookup) {
        return;
      }
      this._applyKnownSeasons([]);
    } finally {
      if (token === this._seasonLookup) {
        this._seasonsLoading = false;
      }
    }
  }

  private _pressAll(): void {
    this._selectedSeasons = new Set(this._knownSeasons.map((season) => season.season_number));
  }

  private _pressUnknownAll(): void {
    this._allSeasons = !this._allSeasons;
    if (this._allSeasons) {
      this._seasonText = '';
    }
  }

  private _pressSeason(season: number): void {
    const next = new Set(this._selectedSeasons);
    if (next.has(season)) {
      next.delete(season);
    } else {
      next.add(season);
    }
    this._selectedSeasons = next;
  }

  private _closePicker(): void {
    this._picker = null;
    this._pickerError = null;
  }

  private _closePickerUnlessListed(results: SearchItem[]): void {
    const picker = this._picker;
    if (!picker) {
      return;
    }
    const stillListed = results.some((item) => item.id === picker.id && item.media_type === picker.media_type);
    if (!stillListed) {
      this._closePicker();
    }
  }

  private async _confirmSeasons(): Promise<void> {
    const item = this._picker;
    if (!item) {
      return;
    }
    if (this._seasonsLoading) {
      return;
    }
    if (item.media_type !== 'tv') {
      await this._submit(item);
      return;
    }
    if (this._knownSeasons.length > 0) {
      const seasons = [...this._selectedSeasons].sort((a, b) => a - b);
      if (seasons.length === 0) {
        this._pickerError = 'Select at least one season.';
        return;
      }
      const everySeason = this._knownSeasons.every((season) => this._selectedSeasons.has(season.season_number));
      await this._submit(item, everySeason ? undefined : seasons);
      return;
    }

    const typed = parseSeasonNumbers(this._seasonText);
    if (typed === null) {
      this._pickerError = 'Enter season numbers separated by commas.';
      return;
    }
    if (typed.length > 0) {
      await this._submit(item, typed);
      return;
    }
    if (!this._allSeasons) {
      this._pickerError = 'Select at least one season.';
      return;
    }
    await this._submit(item);
  }

  private async _submit(item: SearchItem, seasons?: number[]): Promise<void> {
    this._requestingId = item.id;
    this._pickerError = null;
    try {
      await requestMedia(this.hass, this.config.config_entry_id, item.media_type, item.id, seasons);
      this._requestedIds = new Set(this._requestedIds).add(item.id);
      this._lastRequest = {
        title: titleOf(item),
        mediaType: item.media_type,
        posterUrl: posterUrl(item.poster_path),
        status: 'pending',
        seasonCount: seasons && seasons.length > 0 ? seasons.length : null,
        seasons: item.media_type === 'tv' ? (seasons ?? []) : null,
        tmdbId: item.id,
        createdAt: new Date().toISOString(),
      };
      this._picker = null;
      this._notify(`Requested ${titleOf(item)} in Seerr`);
      await this._loadLatest();
    } catch (err) {
      const message = errorMessage(err);
      if (this._picker) {
        this._pickerError = message;
      } else {
        this._error = message;
      }
      this._notify(`Could not request ${titleOf(item)}: ${message}`);
    } finally {
      this._requestingId = null;
    }
  }

  private _notify(message: string): void {
    this.dispatchEvent(
      new CustomEvent('hass-notification', {
        detail: { message },
        bubbles: true,
        composed: true,
      }),
    );
  }

  static styles = css`
    :host {
      display: block;
    }

    ha-card {
      display: block;
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #111);
      border-radius: var(--ha-card-border-radius, 12px);
      overflow: hidden;
    }

    .card {
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 16px;
    }

    .title {
      margin: 0;
      font-size: 18px;
    }

    .search,
    .manual input {
      width: 100%;
      box-sizing: border-box;
      padding: 10px 12px;
      border-radius: 8px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: inherit;
      font: inherit;
    }

    .hint,
    .error {
      margin: 0;
      font-size: 13px;
    }

    .hint {
      color: var(--secondary-text-color, #666);
    }

    .error {
      color: var(--error-color, #b00020);
    }

    .results {
      display: flex;
      flex-direction: column;
      gap: 8px;
      max-height: min(70vh, 32rem);
      overflow-x: hidden;
      overflow-y: auto;
      -webkit-overflow-scrolling: touch;
      overscroll-behavior-y: contain;
      touch-action: pan-y;
    }

    .result,
    .latest {
      display: flex;
      gap: 12px;
      padding: 8px;
      border-radius: 8px;
      background: var(--secondary-background-color, #f4f4f4);
    }

    .result {
      flex-direction: column;
      align-items: stretch;
    }

    .latest {
      align-items: center;
    }

    button.badge {
      display: flex;
      align-items: center;
      gap: 12px;
      width: 100%;
      min-width: 0;
      margin: 0;
      padding: 0;
      border: none;
      border-radius: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      font-weight: 400;
      text-align: left;
      text-transform: none;
      cursor: pointer;
    }

    button.badge .status {
      margin-top: 0;
    }

    .latest.empty {
      color: var(--secondary-text-color, #666);
      font-size: 14px;
    }

    .poster {
      width: 48px;
      height: 72px;
      flex: 0 0 auto;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
      border-radius: 4px;
      background: var(--divider-color, #ddd);
      font-size: 11px;
    }

    .poster.small {
      width: 40px;
      height: 60px;
    }

    .poster img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .info {
      flex: 1;
      min-width: 0;
    }

    .result-title,
    .eyebrow {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .result-title {
      font-weight: 600;
    }

    .eyebrow {
      font-size: 11px;
      letter-spacing: 0.04em;
      text-transform: uppercase;
      color: var(--secondary-text-color, #666);
    }

    .meta {
      font-size: 12px;
      color: var(--secondary-text-color, #666);
    }

    button {
      flex: 0 0 auto;
      border: none;
      border-radius: 16px;
      padding: 6px 12px;
      background: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      cursor: pointer;
    }

    button:disabled {
      opacity: 0.6;
      cursor: default;
    }

    button.ghost {
      background: transparent;
      color: var(--primary-text-color, #111);
      border: 1px solid var(--divider-color, #ccc);
    }

    .reveal {
      display: grid;
      grid-template-rows: 0fr;
      animation: season-slide 420ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    .reveal-clip {
      min-height: 0;
      overflow: hidden;
    }

    .picker {
      display: flex;
      flex-direction: column;
      gap: 8px;
      margin-top: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--divider-color, #ccc);
      opacity: 0;
      transform: translateY(-12px);
      animation: season-rise 420ms cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }

    @keyframes season-slide {
      to {
        grid-template-rows: 1fr;
      }
    }

    @keyframes season-rise {
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      .reveal,
      .picker {
        animation: none;
        grid-template-rows: 1fr;
        opacity: 1;
        transform: none;
      }
    }

    .manual {
      display: flex;
      flex-direction: column;
      align-items: stretch;
      gap: 8px;
      font-size: 14px;
    }

    .season-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 6px 0;
    }

    button.seg {
      width: 100%;
      min-width: 0;
      margin: 0;
      border-radius: 0;
      border: 1px solid var(--divider-color, #888);
      border-left-width: 0;
      padding: 8px 0;
      background: transparent;
      color: var(--primary-text-color, #111);
      font-size: 13px;
      font-weight: 600;
    }

    .season-grid button.seg:nth-child(4n + 1) {
      border-left-width: 1px;
      border-radius: 16px 0 0 16px;
    }

    .season-grid button.seg:nth-child(4n) {
      border-radius: 0 16px 16px 0;
    }

    .season-grid button.seg:last-child {
      border-top-right-radius: 16px;
      border-bottom-right-radius: 16px;
    }

    .season-grid button.seg:nth-child(4n + 1):last-child {
      border-radius: 16px;
    }

    button.seg[aria-pressed='true'] {
      z-index: 1;
      background: var(--primary-color, #03a9f4);
      border-color: var(--primary-color, #03a9f4);
      color: var(--text-primary-color, #fff);
    }

    button.seg[aria-pressed='true']:has(+ button.seg[aria-pressed='true']:not(:nth-child(4n + 1))) {
      border-right-color: transparent;
    }

    button.seg[aria-pressed='true'] + button.seg[aria-pressed='true']:not(:nth-child(4n + 1)) {
      box-shadow: inset 2px 0 0 #fff;
    }

    .picker-actions {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
    }

    .status {
      display: inline-block;
      margin-top: 4px;
      padding: 2px 8px;
      border-radius: 12px;
      font-size: 11px;
      font-weight: 600;
      background: var(--divider-color, #ddd);
    }

    .status-available {
      background: var(--success-color, #2e7d32);
      color: #fff;
    }

    .status-pending,
    .status-approved,
    .status-processing {
      background: var(--warning-color, #f9a825);
      color: var(--text-primary-color, #111);
    }

    .status-declined,
    .status-failed {
      background: var(--error-color, #b00020);
      color: #fff;
    }
  `;
}
