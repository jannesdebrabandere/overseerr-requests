import { LitElement, css, html, type PropertyValues, type TemplateResult } from 'lit';
import { customElement, property, state } from 'lit/decorators.js';

import type { ConfigEntry, HomeAssistant, SeerrRequestCardConfig } from './types';

@customElement('seerr-request-card-editor')
export class SeerrRequestCardEditor extends LitElement {
  @property({ attribute: false }) public hass!: HomeAssistant;

  @state() private _config!: SeerrRequestCardConfig;

  @state() private _entries: ConfigEntry[] = [];

  @state() private _error: string | null = null;

  private _entriesRequested = false;

  public setConfig(config: SeerrRequestCardConfig): void {
    this._config = {
      ...config,
      type: 'custom:seerr-request-card',
      config_entry_id: config.config_entry_id ?? '',
    };
  }

  protected updated(changed: PropertyValues): void {
    if (changed.has('hass') && this.hass && !this._entriesRequested) {
      this._entriesRequested = true;
      void this._loadEntries();
    }
  }

  private async _loadEntries(): Promise<void> {
    try {
      this._entries = await this.hass.connection.sendMessagePromise<ConfigEntry[]>({
        type: 'config_entries/get',
        domain: 'overseerr',
      });
      this._error = null;
    } catch (err) {
      this._error = err instanceof Error ? err.message : 'Could not load Seerr instances';
    }
  }

  private _update(patch: Partial<SeerrRequestCardConfig>): void {
    const config = { ...this._config, ...patch };
    this._config = config;
    this.dispatchEvent(
      new CustomEvent('config-changed', {
        detail: { config },
        bubbles: true,
        composed: true,
      }),
    );
  }

  protected render(): TemplateResult {
    if (!this._config) {
      return html``;
    }
    return html`
      <div class="editor">
        <label>
          Name
          <input
            .value=${this._config.name ?? ''}
            placeholder="Optional card title"
            @input=${(event: Event) => {
              const value = (event.target as HTMLInputElement).value;
              this._update({ name: value.trim() ? value : undefined });
            }}
          />
        </label>
        <label>
          Seerr instance
          <select
            .value=${this._config.config_entry_id}
            @change=${(event: Event) => this._update({ config_entry_id: (event.target as HTMLSelectElement).value })}
          >
            <option value="">Select a Seerr instance</option>
            ${this._entries.map(
              (entry) => html`<option value=${entry.entry_id}>${entry.title || entry.entry_id}</option>`,
            )}
          </select>
        </label>
        <label>
          TMDB API key
          <input
            type="password"
            autocomplete="off"
            .value=${this._config.tmdb_api_key ?? ''}
            placeholder="Needed to list TV seasons"
            @input=${(event: Event) => {
              const value = (event.target as HTMLInputElement).value.trim();
              this._update({ tmdb_api_key: value || undefined });
            }}
          />
        </label>
        ${this._error ? html`<p class="error">${this._error}</p>` : ''}
      </div>
    `;
  }

  static styles = css`
    .editor {
      display: flex;
      flex-direction: column;
      gap: 12px;
      padding: 8px 0;
    }

    label {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 14px;
      color: var(--primary-text-color);
    }

    input,
    select {
      padding: 8px 10px;
      border-radius: 8px;
      border: 1px solid var(--divider-color, #ccc);
      background: var(--card-background-color, #fff);
      color: var(--primary-text-color, #111);
      font: inherit;
    }

    .error {
      margin: 0;
      color: var(--error-color, #b00020);
      font-size: 13px;
    }
  `;
}
