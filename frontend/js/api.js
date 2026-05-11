/**
 * api.js — Alle API-Aufrufe an das Backend via Nginx-Proxy auf /api/
 *
 * - JWT (Access-Token) wird im localStorage gespeichert und bei jeder Anfrage mitgeschickt
 * - Refresh-Token wird separat gespeichert und bei 401 automatisch verwendet
 * - Bei abgelaufenem Access-Token: transparenter Refresh + Retry der ursprünglichen Anfrage
 * - Bei ungültigem Refresh-Token: Logout (Tokens löschen, App zeigt Login)
 */

const API = {
  _base: '/api',

  _token: localStorage.getItem('token'),
  _refreshToken: localStorage.getItem('refresh_token'),

  setTokens(access, refresh) {
    this._token = access;
    this._refreshToken = refresh;
    if (access) localStorage.setItem('token', access);
    else localStorage.removeItem('token');
    if (refresh) localStorage.setItem('refresh_token', refresh);
    else localStorage.removeItem('refresh_token');
  },

  _headers() {
    const h = { 'Content-Type': 'application/json' };
    if (this._token) h['Authorization'] = `Bearer ${this._token}`;
    return h;
  },

  async _refreshAccessToken() {
    if (!this._refreshToken) return false;
    try {
      const res = await fetch(`${this._base}/auth/refresh`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh_token: this._refreshToken }),
      });
      if (!res.ok) {
        this.setTokens(null, null);
        return false;
      }
      const data = await res.json();
      this.setTokens(data.access_token, data.refresh_token);
      return true;
    } catch {
      return false;
    }
  },

  async _req(method, path, body = null) {
    const opts = { method, headers: this._headers() };
    if (body !== null) opts.body = JSON.stringify(body);
    const res = await fetch(`${this._base}${path}`, opts);

    // Access-Token abgelaufen → einmal transparent erneuern und Anfrage wiederholen
    if (res.status === 401 && this._refreshToken) {
      const refreshed = await this._refreshAccessToken();
      if (refreshed) {
        const opts2 = { method, headers: this._headers() };
        if (body !== null) opts2.body = JSON.stringify(body);
        const res2 = await fetch(`${this._base}${path}`, opts2);
        if (res2.status === 204) return null;
        const ct2 = res2.headers.get('content-type') || '';
        const data2 = ct2.includes('application/json')
          ? await res2.json()
          : { detail: await res2.text() };
        if (!res2.ok) throw new Error(data2.detail || `HTTP ${res2.status}`);
        return data2;
      }
    }

    if (res.status === 204) return null;
    const ct = res.headers.get('content-type') || '';
    const data = ct.includes('application/json')
      ? await res.json()
      : { detail: await res.text() };
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  },

  // ── Authentifizierung ────────────────────────────────────────────────────

  async login(username, password) {
    // Login nutzt application/x-www-form-urlencoded (Standard für OAuth2-Formulare)
    const form = new URLSearchParams();
    form.append('username', username);
    form.append('password', password);
    const res = await fetch(`${this._base}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: form,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || 'Login failed');
    return data;  // { access_token, refresh_token, token_type }
  },

  async logout() {
    if (this._refreshToken) {
      try {
        await fetch(`${this._base}/auth/logout`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: this._refreshToken }),
        });
      } catch { /* ignore network errors on logout */ }
    }
    this.setTokens(null, null);
  },

  register(username, email, password) {
    return this._req('POST', '/auth/register', { username, email, password });
  },

  getMe() {
    return this._req('GET', '/auth/me');
  },

  // ── Decks (Lernkarten-Stapel) ────────────────────────────────────────────

  getDecks()              { return this._req('GET', '/decks/'); },
  createDeck(title, desc) { return this._req('POST', '/decks/', { title, description: desc || null }); },
  deleteDeck(id)          { return this._req('DELETE', `/decks/${id}`); },

  // ── Karten ───────────────────────────────────────────────────────────────

  getCards(deckId)                    { return this._req('GET', `/decks/${deckId}/cards`); },
  createCard(deckId, front, back)     { return this._req('POST', `/decks/${deckId}/cards`, { front, back }); },
  deleteCard(cardId)                  { return this._req('DELETE', `/cards/${cardId}`); },

  // ── Study-Modus ──────────────────────────────────────────────────────────

  getStudyCards(deckId)               { return this._req('GET', `/decks/${deckId}/study`); },
  submitAnswer(deckId, cardId, known) { return this._req('POST', `/decks/${deckId}/study`, { card_id: cardId, known }); },
  getProgress(deckId)                 { return this._req('GET', `/decks/${deckId}/progress`); },
};
