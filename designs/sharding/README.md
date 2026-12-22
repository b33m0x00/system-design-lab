# Sharding

## Problem

> Your database has outgrown the biggest machine you can buy.
> Your goal is to split it across many machines so every query still finds its data quickly, and you can add machines later without downtime.

Part 2 scenario: the day. Source: [devmaxx.dev day 17](https://www.devmaxx.dev/advent/day/17).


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
