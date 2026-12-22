# Metrics pipeline

## Problem

> Every server in your company reports its CPU, latency and error counts every few seconds, and the dashboards have started to lag.
> Your goal is to design the pipeline that takes in every point, never drops one, and still charts a year of history quickly.

Part 2 scenario: the outage. Source: [devmaxx.dev day 16](https://www.devmaxx.dev/advent/day/16).


## 1. Requirements

**Functional**
- ...

**Non-functional** (latency, availability, consistency, durability, scale)
- ...

**Out of scope**
- ...

## 2. Back-of-envelope estimates

| Quantity | Estimate | How |
|---|---|---|
| Writes / sec | | |
| Reads / sec | | |
| Storage (5 years) | | |
| Bandwidth | | |

## 3. API

```
METHOD /path  ->  response
```

## 4. Data model

Tables / keys, and why this store.

## 5. High-level design

Diagram (docs/diagram) and a walk-through of one request end to end.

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

Hardware, scenario, RPS, p50 / p95 / p99, error rate. Expected vs measured.

## 10. What broke and what I learned

-

## Resources

- Problem prompt: devmaxx.dev
-
