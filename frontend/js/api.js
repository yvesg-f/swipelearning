/**
 * api.js — Alle API-Aufrufe an das Backend via Nginx-Proxy auf /api/
 *
 * - Das Frontend ist eine Single Page Application (SPA) — kein Page-Reload
 * - JWT wird im localStorage gespeichert und bei jeder Anfrage mitgeschickt
 * - Alle Anfragen gehen an /api/* → Nginx leitet sie zum Backend weiter
 *   (Browser sieht nur eine Origin → kein CORS-Problem)
 */

const API = {
  _base: '/api',

  // JWT aus dem localStorage laden (bleibt nach Page-Reload erhalten)
  _token: localStorage.getItem('token'),

  setToken(token) {
    // Token setzen (nach Login) oder löschen (nach Logout)
    this._token = token;
    if (token) localStorage.setItem('token', token);
    else localStorage.removeItem('token');
  },

  _headers() {
    // Standard-Header für alle JSON-Anfragen
    const h = { 'Content-Type': 'application/json' };
    // JWT als Bearer-Token anhängen: "Authorization: Bearer <token>"
    if (this._token) h['Authorization'] = `Bearer ${this._token}`;
    return h;
  },

  async _req(method, path, body = null) {
    // Zentrale Hilfsfunktion für alle API-Anfragen
    const opts = { method, headers: this._headers() };
    if (body !== null) opts.body = JSON.stringify(body);
    const res = await fetch(`${this._base}${path}`, opts);

    // 204 No Content hat keinen Body
    if (res.status === 204) return null;

    // JSON parsen, falls der Server JSON zurückgibt
    const ct = res.headers.get('content-type') || '';
    const data = ct.includes('application/json')
      ? await res.json()
      : { detail: await res.text() };

    // Fehler werfen, damit der Aufrufer sie mit try/catch abfangen kann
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
    return data;  // { access_token: "...", token_type: "bearer" }
  },

  register(username, email, password) {
    // Neuen Account anlegen
    return this._req('POST', '/auth/register', { username, email, password });
  },

  getMe() {
    // Eigenes Profil abrufen — prüft gleichzeitig ob das Token noch gültig ist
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
