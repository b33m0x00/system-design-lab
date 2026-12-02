// Simulates ad clicks against the redirect endpoint.
//
// One link:    k6 run -e CODE=<code> loadtest/redirect.js
// Many links:  k6 run -e LINKS=1000 loadtest/redirect.js
//              (setup creates the links; traffic is skewed: 80% of clicks hit the hottest 20%)
//
// Knobs: RATE (requests/s, default 200), DURATION (default 30s),
//        CAMPAIGN (campaignId for created links, default "loadtest"), BASE_URL.
import http from 'k6/http';
import { check } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8080';
const RATE = Number(__ENV.RATE || 200);
const LINKS = Number(__ENV.LINKS || 0);
const CAMPAIGN = __ENV.CAMPAIGN || 'loadtest';

export const options = {
  setupTimeout: '5m',
  scenarios: {
    clicks: {
      executor: 'constant-arrival-rate',   // fixed requests/s, independent of response time
      rate: RATE,
      timeUnit: '1s',
      duration: __ENV.DURATION || '30s',
      preAllocatedVUs: Math.max(50, Math.ceil(RATE / 20)),
      maxVUs: Math.max(200, RATE),
    },
  },
  thresholds: {
    http_req_duration: ['p(95)<100'],      // fail the run if p95 > 100 ms
    http_req_failed: ['rate<0.01'],        // or more than 1% errors
  },
};

export function setup() {
  if (__ENV.CODE) return { codes: [__ENV.CODE] };
  if (!LINKS) throw new Error('pass -e CODE=<code> or -e LINKS=<n>');

  const codes = [];
  for (let i = 0; i < LINKS; i++) {
    const res = http.post(
      `${BASE_URL}/links`,
      JSON.stringify({ longUrl: `https://example.com/ad/${i}`, campaignId: CAMPAIGN }),
      { headers: { 'Content-Type': 'application/json' } },
    );
    if (res.status !== 201) throw new Error(`create failed: ${res.status} ${res.body}`);
    codes.push(res.json('code'));
  }
  return { codes };
}

function pick(codes) {
  if (codes.length === 1) return codes[0];
  const hot = Math.max(1, Math.floor(codes.length * 0.2));
  return Math.random() < 0.8
    ? codes[Math.floor(Math.random() * hot)]                              // 80% → hottest 20%
    : codes[hot + Math.floor(Math.random() * (codes.length - hot))];      // 20% → the rest
}

export default function (data) {
  // redirects: 0 → measure only our service, don't follow to the long URL
  const res = http.get(`${BASE_URL}/${pick(data.codes)}`, { redirects: 0 });
  check(res, { 'is 302': (r) => r.status === 302 });
}
