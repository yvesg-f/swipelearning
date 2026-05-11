/**
 * app.js — Application state and UI logic
 */

// ── State ─────────────────────────────────────────────────────────────────────
const state = {
  currentDeckId: null,
  currentDeckTitle: '',
  studyCards: [],
  cardIndex: 0,
  isFlipped: false,
  knownCount: 0,
};

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  if (API._token) {
    showApp();
  }
});

// ── View Management ───────────────────────────────────────────────────────────
function showApp() {
  API.getMe()
    .then(user => {
      document.getElementById('nav-username').textContent = user.username;
      document.getElementById('auth-view').classList.add('hidden');
      document.getElementById('app-view').classList.remove('hidden');
      showView('dashboard');
    })
    .catch(err => {
      API.setTokens(null, null);
      showError('login-error', 'Login failed: ' + err.message);
    });
}

function showView(view) {
  document.getElementById('dashboard-view').classList.add('hidden');
  document.getElementById('deck-detail-view').classList.add('hidden');
  document.getElementById('study-view').classList.add('hidden');
  document.getElementById(`${view}-view`).classList.remove('hidden');
  if (view === 'dashboard') loadDecks();
}

// ── Auth ──────────────────────────────────────────────────────────────────────
function switchTab(tab) {
  const isLogin = tab === 'login';
  document.getElementById('login-form').classList.toggle('hidden', !isLogin);
  document.getElementById('register-form').classList.toggle('hidden', isLogin);
  document.getElementById('tab-login').classList.toggle('active', isLogin);
  document.getElementById('tab-register').classList.toggle('active', !isLogin);
  clearErrors();
}

async function handleLogin(e) {
  e.preventDefault();
  const btn = document.getElementById('login-btn');
  const username = document.getElementById('login-username').value.trim();
  const password = document.getElementById('login-password').value;
  btn.disabled = true;
  btn.textContent = 'Signing in…';
  try {
    const data = await API.login(username, password);
    API.setTokens(data.access_token, data.refresh_token);
    showApp();
  } catch (err) {
    showError('login-error', err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = 'Sign In';
  }
}

async function handleRegister(e) {
  e.preventDefault();
  const btn = document.getElementById('register-btn');
  const username = document.getElementById('reg-username').value.trim();
  const email    = document.getElementById('reg-email').value.trim();
  const password = document.getElementById('reg-password').value;
  btn.disabled = true;
  btn.textContent = 'Creating account…';
  try {
    await API.register(username, email, password);
    // Auto-login after registration
    const data = await API.login(username, password);
    API.setTokens(data.access_token, data.refresh_token);
    showApp();
  } catch (err) {
    showError('register-error', err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = 'Create Account';
  }
}

async function handleLogout() {
  await API.logout();
  document.getElementById('app-view').classList.add('hidden');
  document.getElementById('auth-view').classList.remove('hidden');
  document.getElementById('login-username').value = '';
  document.getElementById('login-password').value = '';
  switchTab('login');
}

// ── Dashboard ─────────────────────────────────────────────────────────────────
async function loadDecks() {
  try {
    const decks = await API.getDecks();
    renderDecks(decks);
  } catch (err) {
    console.error('Failed to load decks:', err);
  }
}

function renderDecks(decks) {
  const grid = document.getElementById('decks-grid');
  const empty = document.getElementById('no-decks');
  if (!decks.length) {
    grid.innerHTML = '';
    empty.classList.remove('hidden');
    return;
  }
  empty.classList.add('hidden');
  grid.innerHTML = decks.map(d => `
    <div class="deck-card" onclick="openDeck(${d.id}, '${escHtml(d.title)}', '${escHtml(d.description || '')}')">
      <div class="deck-card-title">${escHtml(d.title)}</div>
      <div class="deck-card-desc">${escHtml(d.description || '')}</div>
      <div class="deck-card-meta"><span>${d.card_count} card${d.card_count !== 1 ? 's' : ''}</span></div>
    </div>
  `).join('');
}

// ── Deck Modal ────────────────────────────────────────────────────────────────
function showDeckModal() {
  document.getElementById('deck-modal').classList.remove('hidden');
  document.getElementById('new-deck-title').focus();
}

function hideDeckModal() {
  document.getElementById('deck-modal').classList.add('hidden');
  document.getElementById('new-deck-title').value = '';
  document.getElementById('new-deck-desc').value = '';
  document.getElementById('deck-modal-error').classList.add('hidden');
}

function closeDeckModal(e) {
  if (e.target === document.getElementById('deck-modal')) hideDeckModal();
}

async function handleCreateDeck(e) {
  e.preventDefault();
  const title = document.getElementById('new-deck-title').value.trim();
  const desc  = document.getElementById('new-deck-desc').value.trim();
  try {
    await API.createDeck(title, desc);
    hideDeckModal();
    loadDecks();
  } catch (err) {
    showError('deck-modal-error', err.message);
  }
}

// ── Deck Detail ───────────────────────────────────────────────────────────────
async function openDeck(deckId, title, desc) {
  state.currentDeckId = deckId;
  state.currentDeckTitle = title;
  document.getElementById('deck-detail-title').textContent = title;
  document.getElementById('deck-detail-desc').textContent = desc;
  document.getElementById('card-front').value = '';
  document.getElementById('card-back').value = '';
  showView('deck-detail');
  await loadCards();
}

async function loadCards() {
  try {
    const cards = await API.getCards(state.currentDeckId);
    renderCards(cards);
  } catch (err) {
    console.error('Failed to load cards:', err);
  }
}

function renderCards(cards) {
  const list  = document.getElementById('cards-list');
  const empty = document.getElementById('no-cards');
  const title = document.getElementById('cards-count-title');
  title.textContent = `Cards (${cards.length})`;
  const studyBtn = document.getElementById('study-btn');
  studyBtn.disabled = cards.length === 0;

  if (!cards.length) {
    list.innerHTML = '';
    empty.classList.remove('hidden');
    return;
  }
  empty.classList.add('hidden');
  list.innerHTML = cards.map(c => `
    <div class="card-item" id="card-item-${c.id}">
      <div class="card-item-content">
        <div class="card-item-front">${escHtml(c.front)}</div>
        <div class="card-item-back">${escHtml(c.back)}</div>
      </div>
      <button class="card-item-delete" onclick="deleteCard(${c.id})" title="Delete card">✕</button>
    </div>
  `).join('');
}

async function handleAddCard(e) {
  e.preventDefault();
  const front = document.getElementById('card-front').value.trim();
  const back  = document.getElementById('card-back').value.trim();
  try {
    await API.createCard(state.currentDeckId, front, back);
    document.getElementById('card-front').value = '';
    document.getElementById('card-back').value = '';
    await loadCards();
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

async function deleteCard(cardId) {
  if (!confirm('Delete this card?')) return;
  try {
    await API.deleteCard(cardId);
    document.getElementById(`card-item-${cardId}`)?.remove();
    await loadCards();
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

async function confirmDeleteDeck() {
  if (!confirm(`Delete the deck "${state.currentDeckTitle}" and all its cards?`)) return;
  try {
    await API.deleteDeck(state.currentDeckId);
    showView('dashboard');
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

// ── Study Mode ────────────────────────────────────────────────────────────────
async function startStudy() {
  try {
    const cards = await API.getStudyCards(state.currentDeckId);
    if (!cards.length) { alert('No cards to study!'); return; }
    // Shuffle
    state.studyCards = cards.sort(() => Math.random() - 0.5);
    state.cardIndex  = 0;
    state.knownCount = 0;
    document.getElementById('study-deck-title').textContent = state.currentDeckTitle;
    document.getElementById('study-complete').classList.add('hidden');
    document.getElementById('study-card-area').classList.remove('hidden');
    showView('study');
    showStudyCard();
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

function exitStudy() {
  showView('deck-detail');
}

function showStudyCard() {
  const card = state.studyCards[state.cardIndex];
  document.getElementById('card-front-text').textContent = card.front;
  document.getElementById('card-back-text').textContent  = card.back;

  // Reset flip
  state.isFlipped = false;
  const fc = document.getElementById('flashcard');
  fc.classList.remove('flipped');
  document.getElementById('answer-btns').classList.add('hidden');

  updateProgress();
}

function flipCard() {
  if (state.isFlipped) return;
  state.isFlipped = true;
  document.getElementById('flashcard').classList.add('flipped');
  // Show answer buttons after flip animation
  setTimeout(() => {
    document.getElementById('answer-btns').classList.remove('hidden');
  }, 300);
}

async function submitAnswer(known) {
  const card = state.studyCards[state.cardIndex];
  if (known) state.knownCount++;
  try {
    await API.submitAnswer(state.currentDeckId, card.id, known);
  } catch (err) {
    console.warn('Progress save failed:', err);
  }

  state.cardIndex++;
  if (state.cardIndex >= state.studyCards.length) {
    showStudyComplete();
  } else {
    showStudyCard();
  }
}

function updateProgress() {
  const total    = state.studyCards.length;
  const reviewed = state.cardIndex;
  const pct      = total ? (reviewed / total) * 100 : 0;
  document.getElementById('progress-fill').style.width = pct + '%';
  document.getElementById('progress-text').textContent = `${reviewed} / ${total}`;
  document.getElementById('known-text').textContent    = `✓ ${state.knownCount} known`;
}

function showStudyComplete() {
  updateProgress();
  const total   = state.studyCards.length;
  const unknown = total - state.knownCount;
  document.getElementById('complete-stats').textContent =
    `You knew ${state.knownCount} out of ${total} cards. ${unknown} to review.`;
  document.getElementById('study-card-area').classList.add('hidden');
  document.getElementById('study-complete').classList.remove('hidden');
}

async function restartStudy() {
  state.studyCards = state.studyCards.sort(() => Math.random() - 0.5);
  state.cardIndex  = 0;
  state.knownCount = 0;
  document.getElementById('study-complete').classList.add('hidden');
  document.getElementById('study-card-area').classList.remove('hidden');
  showStudyCard();
}

// ── Helpers ───────────────────────────────────────────────────────────────────
function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function showError(id, msg) {
  const el = document.getElementById(id);
  el.textContent = msg;
  el.classList.remove('hidden');
}

function clearErrors() {
  ['login-error', 'register-error', 'deck-modal-error'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.add('hidden');
  });
}
