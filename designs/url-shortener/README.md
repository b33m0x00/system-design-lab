# URL shortener

> A service that turns a long URL into a short one and sends people on their way.

## 1. Requirements

**Functional**
- Create short link for a longer url for every ad campaign
- Redirect to the lonnger url
- Count clicks
- View the click counts

**Non-functional** (latency, availability, consistency, durability, scale)
- Each link should be unique
- Links are kept for 5 years

**Out of scope**
- QR codes
- A/B testing
- Users accounts and roles

## 2. Back-of-envelope estimates

| Quantity | Estimate | How |
|---|---|---|
| Writes / sec | ~580 | 50,000,000 / 86,400 |
| Reads / sec | 29,000 | 580 w/s x 50 |
| Storage (5 years) | 45.6 TB | 50,000,000 x 365 days x 5 years x 500 bytes|
| Code length | 7 | 62^6 < 50,000,000 * 365 days * 5 years < 62^7|
| Bandwidth | 14.5 MB/s | 29000 r/s * 500 bytes / 1,000,000 bytes|

## 3. API

### Redirect
```
GET /{code}
302 Location: <longUrl>
404 no long url with this code
```

### Create short link
```
POST /links
Body: { longUrl: 'https://...', campaignId: 'campaign id' }
201 Created { longUrl: 'https://...', code: 'xxx...', shortUrl: 'https://sho.rt/xxx...' }
422 invalid Url
```

### Stats
```
GET /links/{code}/stats
200 OK  { clicks: 0, updatedAt: '2026-12-02T18:40:05Z' }
404 Not Found Code is not found
```

## 4. Data model

```mermaid
erDiagram
    ShortLinks ||--|| Stats : contains
    ShortLinks {
        long id PK
        string code UK
        string longUrl
        string campaignId
        date   createdAt
    }
    Stats {
        long id PK
        lont count
        long shortLinkId FK
        date createdAt
        date updatedAt
    }
```

## 5. High-level design

### Redirect flow

```mermaid
sequenceDiagram
    participant U as User
    participant A as API
    participant R as Cache
    participant P as Database
    participant Q as Queue
    participant W as Worker

    U->>A: GET /code
    A->>R: GET code

    alt cache hit
        R-->>A: long URL
    else cache miss
        R-->>A: nothing
        A->>P: SELECT by code
        P-->>A: long URL
        A->>R: SET code (with TTL)
    end
    par
        A-->>U: 302 Location: long URL
    and
        A-)Q: click event (code, timestamp)
    end
    Q->>W: Click event
    W->>P: Increment counter
```

## 6. Deep dives and trade-offs

| Decision | Options considered | Chosen | Why |
|---|---|---|---|
| | | | |

## 7. AWS mapping

| Local piece | AWS service | Notes / cost |
|---|---|---|
| | | |

## 8. Threat model

| Threat | Impact | Mitigation |
|---|---|---|
| | | |

## 9. Load test results

### Setup

| | |
|---|---|
| Machine | Apple M5 Pro, 48 GB RAM; Docker Desktop with 18 CPUs / 7.7 GB |
| Stack | nginx → 3 × API (FastAPI, 1 uvicorn process each) → Redis (cache + stream) → Postgres; 1 worker |
| Load generator | k6 (`loadtest/redirect.js`) in Docker on the compose network, hitting nginx |
| Scenario | `constant-arrival-rate` on `GET /{code}`, redirects not followed |
| Traffic shape | 1 link, or 1,000 links with 80% of clicks on the hottest 20% |
| Pass criteria | p95 < 100 ms, errors < 1%, clicks counted == redirects served |

### Results

| Run | Rate | Duration | Requests | p50 | p95 | Max | Errors | Clicks counted |
|---|---|---|---|---|---|---|---|---|
| Smoke, 1 link | 200/s | 30 s | 6,001 | ~1.0 ms | 1.54 ms | 13.6 ms | 0% | 6,001 ✓ |
| Worker stopped ~8 s mid-run | 200/s | 20 s | 4,001 | – | – | – | 0% | 4,001 ✓ |
| Probe, 1,000 links | 3,237/s | 2 min | 389,952 | 0.68 ms | 2.12 ms | 80 ms | 0% | 389,952 ✓ |
| **Stress, 1,000 links** (planned 60 min / 11.7 M, stopped early) | 3,247/s | 12 min | 2,343,482 | 0.66 ms | 1.92 ms | 85 ms | 0% | 2,343,489 (+7)¹ |

¹ 7 more clicks counted than k6 recorded: requests in flight when the run was stopped (SIGINT) were served and published to the stream, but k6 discarded their responses. No dropped iterations, queue lag 0 at the end.

### Resource use during the stress run (1 min in)

| Container | CPU | RAM |
|---|---|---|
| api × 3 | ~65 % each | ~72 MB each |
| worker | 58 % | 47 MB |
| nginx | 40 % | 34 MB |
| postgres | 20 % | 115 MB |
| redis | 21 % | 30 MB |

Queue lag stayed near 0 (worker keeps up). Measured again at 11 min: same CPU profile, lag 1. k6 itself grew from ~100 MB to ~530 MB RAM (it keeps every sample for percentiles), which is why long runs should stream metrics out instead.

### Expected vs measured

- **Estimate:** ~29,000 reads/s average at full scale. **Measured locally:** ~3,250/s sustained on one laptop with 3 API replicas, p95 ≈ 2 ms, so the redirect path is far from its limit at this rate.
- **Resilience:** with the worker stopped, redirects kept working and events waited in the stream (lag ~1,650); after restart the count caught up to exactly the number of redirects served.
- **First bottleneck to watch:** the single worker process (58 % CPU at 3,250/s). Scaling out = more worker replicas (each has its own consumer name).
- **Risk:** the stream is capped at ~1 M events (`MAXLEN`). If the worker falls behind by more than that, the oldest clicks are trimmed and lost.

### Reproduce

```bash
docker compose up -d --build
docker run --rm -i --network url-shortener_default -e BASE_URL=http://nginx \
  -e LINKS=1000 -e CAMPAIGN=stress -e RATE=3250 -e DURATION=60m \
  grafana/k6 run - < loadtest/redirect.js

# clicks counted for the campaign
docker compose exec postgres psql -U shortener -d shortener -tAc \
  "SELECT sum(s.clicks) FROM link_stats s JOIN short_links l ON l.id = s.short_link_id WHERE l.campaign_id = 'stress'"
```

## 10. What broke and what I learned

-

## Resources

- Problem prompt: devmaxx.dev
-
