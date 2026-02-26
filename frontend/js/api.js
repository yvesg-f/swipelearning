/**
 * api.js — All API calls to the backend via Nginx proxy at /api/
 */

const API = {
  _base: '/api',
  _token: localStorage.getItem('token'),

  setToken(token) {
    this._token = token;
    if (token) localStorage.setItem('token', token);
    else localStorage.removeItem('token');
  },

  _headers() {
    const h = { 'Content-Type': 'application/json' };
    if (this._token) h['Authorization'] = `Bearer ${this._token}`;
    return h;
  },

  async _req(method, path, body = null) {
    const opts = { method, headers: this._headers() };
    if (body !== null) opts.body = JSON.stringify(body);
    const res = await fetch(`${this._base}${path}`, opts);
    if (res.status === 204) return null;
    const ct = res.headers.get('content-type') || '';
    const data = ct.includes('application/json')
      ? await res.json()
      : { detail: await res.text() };
    if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
    return data;
  },

  // Auth — login uses form-encoded body (OAuth2 spec)
  async login(username, password) {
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
    return data;
  },

  register(username, email, password) {
    return this._req('POST', '/auth/register', { username, email, password });
  },

  getMe() {
    return this._req('GET', '/auth/me');
  },

  // Decks
  getDecks()                   { return this._req('GET', '/decks/'); },
  createDeck(title, desc)      { return this._req('POST', '/decks/', { title, description: desc || null }); },
  deleteDeck(id)               { return this._req('DELETE', `/decks/${id}`); },

  // Cards
  getCards(deckId)             { return this._req('GET', `/decks/${deckId}/cards`); },
  createCard(deckId, front, back) { return this._req('POST', `/decks/${deckId}/cards`, { front, back }); },
  deleteCard(cardId)           { return this._req('DELETE', `/cards/${cardId}`); },

  // Study
  getStudyCards(deckId)        { return this._req('GET', `/decks/${deckId}/study`); },
  submitAnswer(deckId, cardId, known) {
    return this._req('POST', `/decks/${deckId}/study`, { card_id: cardId, known });
  },
  getProgress(deckId)          { return this._req('GET', `/decks/${deckId}/progress`); },
};
