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
| [url-shortener](designs/url-shortener) | Web | ID generation, redirects, read-heavy caching | Python | planned |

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
