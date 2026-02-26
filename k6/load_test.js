/**
 * k6 Load Test — SwipeLearning
 *
 * Tests the JWT-protected /api/decks/ endpoint under concurrent load.
 *
 * Run: k6 run k6/load_test.js
 *
 * Requires k6: https://k6.io/docs/get-started/installation/
 */

import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

// ── Custom metrics ────────────────────────────────────────────────────────────
const errorRate   = new Rate('error_rate');
const deckLatency = new Trend('deck_list_latency', true);

// ── Test configuration ────────────────────────────────────────────────────────
export const options = {
  stages: [
    { duration: '10s', target: 5  },   // Ramp up to 5 VUs
    { duration: '30s', target: 20 },   // Hold at 20 VUs (main load)
    { duration: '10s', target: 0  },   // Ramp down
  ],
  thresholds: {
    http_req_duration:  ['p(95)<500'],  // 95% of requests under 500ms
    error_rate:         ['rate<0.05'],  // Less than 5% errors
  },
};

const BASE_URL = __ENV.BASE_URL || 'http://localhost';

// ── Setup: register + login once, share token ─────────────────────────────────
export function setup() {
  const username = `loadtest_${Date.now()}`;
  const email    = `${username}@test.com`;
  const password = 'loadtest123';

  // Register
  const regRes = http.post(
    `${BASE_URL}/api/auth/register`,
    JSON.stringify({ username, email, password }),
    { headers: { 'Content-Type': 'application/json' } }
  );
  check(regRes, { 'registered': r => r.status === 201 });

  // Login
  const loginRes = http.post(
    `${BASE_URL}/api/auth/login`,
    `username=${username}&password=${password}`,
    { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }
  );
  check(loginRes, { 'logged in': r => r.status === 200 });

  const token = loginRes.json('access_token');

  // Create a test deck
  const deckRes = http.post(
    `${BASE_URL}/api/decks/`,
    JSON.stringify({ title: 'Load Test Deck', description: 'k6 test' }),
    { headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` } }
  );
  check(deckRes, { 'deck created': r => r.status === 201 });

  return { token };
}

// ── Main test function (runs per VU per iteration) ────────────────────────────
export default function (data) {
  const headers = {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${data.token}`,
  };

  // 1. List decks (primary load test target — JWT-protected)
  const start    = Date.now();
  const deckRes  = http.get(`${BASE_URL}/api/decks/`, { headers });
  const duration = Date.now() - start;

  deckLatency.add(duration);
  const ok = check(deckRes, {
    'decks status 200': r => r.status === 200,
    'decks is array':   r => Array.isArray(r.json()),
  });
  errorRate.add(!ok);

  // 2. Health check (reveals which backend instance served the request)
  const healthRes = http.get(`${BASE_URL}/api/health`);
  check(healthRes, { 'health ok': r => r.status === 200 });

  sleep(0.5);
}

// ── Teardown: print summary ───────────────────────────────────────────────────
export function teardown(data) {
  console.log('Load test complete. Check thresholds above for pass/fail.');
}
