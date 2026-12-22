# system-design-lab

Classic system design problems, built for real instead of only drawn on a whiteboard.

Each design is:

- **Implemented** as small services, run locally with Docker Compose
- **Load-tested** with k6, with measured numbers next to the back-of-envelope estimates
- **Mapped to AWS**: which managed services would replace the local pieces, and what it would cost
- **Threat-modelled**: how the design gets abused and what stops it

Main language is Python; a few designs where concurrency is the lesson use Go.

## Designs

| Design | Category | Key concepts | Language | Status |
|---|---|---|---|---|
| [url-shortener](designs/url-shortener) | Web | ID generation, redirects, read-heavy caching | Python | done |
| [rate-limiter](designs/rate-limiter) | Limits | token bucket / sliding window, per-key counters | Go | todo |
| [caching-strategies](designs/caching-strategies) | Memory | cache-aside, write-through, eviction, stampedes | Python | todo |
| [pastebin](designs/pastebin) | Storage | blob storage, metadata DB, expiry | Python | todo |
| [url-shortener-launch-day](designs/url-shortener-launch-day) | Load | traffic spikes, hot keys, capacity | Python | todo |
| [news-feed](designs/news-feed) | Feed | fan-out on write vs read, celebrity problem | Python | todo |
| [chat](designs/chat) | Realtime | WebSockets, ordering, offline delivery | Go | todo |
| [notifications](designs/notifications) | Push | queues, dedup, scheduling, quiet hours | Python | todo |
| [ticket-flash-sale](designs/ticket-flash-sale) | Spike | inventory locking, no overselling, queues | Python | todo |
| [search-autocomplete](designs/search-autocomplete) | Search | trie / prefix index, top-k, per-keystroke latency | Python | todo |
| [unique-ids](designs/unique-ids) | IDs | Snowflake-style ids, clock skew, no coordination | Python | todo |
| [video-streaming](designs/video-streaming) | Media | transcoding, adaptive bitrate, CDN, chunked delivery | Python | todo |
| [ride-sharing](designs/ride-sharing) | Geo | geospatial index, geohash/quadtree, location updates, matching | Go | todo |
| [web-crawler](designs/web-crawler) | Crawl | frontier queue, politeness/robots, dedup, distributed fetch | Go | todo |
| [payments](designs/payments) | Payments | idempotency keys, ledger, exactly-once, reconciliation | Python | todo |
| [metrics-pipeline](designs/metrics-pipeline) | Streams | time-series ingest, downsampling/rollups, hot vs cold storage, backpressure | Python | todo |
| [sharding](designs/sharding) | Data | shard keys, consistent hashing, resharding, cross-shard queries | Python | todo |
| [collaborative-docs](designs/collaborative-docs) | Sync | CRDT vs OT, conflict resolution, presence, WebSocket fan-out | Go | todo |
| [game-leaderboard](designs/game-leaderboard) | Ranking | sorted sets (Redis ZSET), rank queries, percentile, sharded counters | Python | todo |
| [multi-region](designs/multi-region) | Recovery | active-active vs active-passive, replication lag, RPO/RTO, failover | Python | todo |
| [job-scheduler](designs/job-scheduler) | Scheduling | distributed queue, leases/visibility timeout, exactly-once-ish, retries/backoff | Go | todo |
| [file-sync](designs/file-sync) | Sync | chunking/content-addressed storage, delta sync, conflict handling, metadata DB | Go | todo |

## Layout

```
designs/<name>/      one folder per design (start from templates/design)
platform/            shared tooling: metrics, dashboards, load-test runner
templates/design/    the README skeleton every design follows
```

## How to run a design

```bash
cd designs/<name>
docker compose up -d
k6 run loadtest/<script>.js
```

Problem prompts come from [devmaxx.dev](https://www.devmaxx.dev); designs, code and write-ups are my own.
