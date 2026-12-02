"""Click counter worker.

Reads click events from the Redis stream, groups them per link, adds the
counts to Postgres in one transaction, then acknowledges the events.

Delivery is at-least-once: if the worker dies after the commit but before
XACK, those events are counted again on restart. Acceptable for ad click
counts; see the README trade-offs.

Run: python -m shortener.worker
"""

import asyncio
import logging
import signal
import socket
from collections import Counter

from redis.exceptions import ResponseError

from .cache import create_redis_client
from .codes import InvalidCode, decode_b62_code
from .config import settings
from .db import create_pool
from .links_repo import add_clicks
from .links_service import CLICKS_STREAM

GROUP = "counters"
CONSUMER = socket.gethostname()      # unique per container, so workers can scale out
BATCH_SIZE = 500
BLOCK_MS = 5_000                     # wait up to 5 s for new events
RECLAIM_IDLE_MS = 30_000             # take over events another consumer left unacked for 30 s

log = logging.getLogger("shortener.worker")


async def ensure_group(redis) -> None:
    """Create the consumer group once; it already existing is fine."""
    try:
        await redis.xgroup_create(CLICKS_STREAM, GROUP, id="0", mkstream=True)
        log.info("created consumer group %s", GROUP)
    except ResponseError as e:
        if "BUSYGROUP" not in str(e):
            raise


async def next_batch(redis) -> list[tuple[str, dict]]:
    """Pending events abandoned by a crashed consumer first, then new ones."""
    claimed = await redis.xautoclaim(
        CLICKS_STREAM, GROUP, CONSUMER, min_idle_time=RECLAIM_IDLE_MS, start_id="0-0", count=BATCH_SIZE
    )
    if claimed[1]:
        return claimed[1]

    response = await redis.xreadgroup(GROUP, CONSUMER, {CLICKS_STREAM: ">"}, count=BATCH_SIZE, block=BLOCK_MS)
    if not response:
        return []

    _stream, entries = response[0]
    return entries


def count_per_link(entries: list[tuple[str, dict]]) -> Counter:
    """Group events by link id. Malformed events are dropped (and still acked)."""
    counts: Counter = Counter()
    for entry_id, fields in entries:
        try:
            counts[decode_b62_code(fields["code"])] += 1
        except (KeyError, InvalidCode):
            log.warning("dropping malformed event %s: %r", entry_id, fields)
    return counts


async def process(entries, pool, redis) -> None:
    counts = count_per_link(entries)

    if counts:
        async with pool.connection() as conn:   # commits on exit, rolls back on error
            await add_clicks(dict(counts), conn)

    # ack only after the commit succeeded
    await redis.xack(CLICKS_STREAM, GROUP, *[entry_id for entry_id, _ in entries])
    log.info("processed %d events for %d links", len(entries), len(counts))


async def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(sig, stop.set)   # docker compose stop → finish batch, exit

    pool = create_pool(settings.database_url)
    await pool.open()
    # socket timeout must outlast the XREADGROUP block, or idle reads time out
    redis = create_redis_client(settings.redis_url, socket_timeout=BLOCK_MS / 1000 + 5)

    try:
        await ensure_group(redis)
        log.info("worker %s started", CONSUMER)

        while not stop.is_set():
            try:
                entries = await next_batch(redis)
                if entries:
                    await process(entries, pool, redis)
            except Exception:
                log.exception("batch failed, retrying in 1 s")   # events stay pending, retried later
                await asyncio.sleep(1)
    finally:
        await redis.aclose()
        await pool.close()
        log.info("worker %s stopped", CONSUMER)


if __name__ == "__main__":
    asyncio.run(main())
