import logging

from .links_repo import find_link_by_code, create_link, next_id, get_stats
from .codes import get_b62_code, decode_b62_code, InvalidCode
from .config import settings

log = logging.getLogger(__name__)

CLICKS_STREAM = "clicks"
CLICKS_STREAM_MAXLEN = 1_000_000


class UrlNotFound(Exception):
    """Exception raised when a URL is not found in the database."""
    pass


async def get_link_by_code(code: str, conn, redis) -> str:
    """Return the long URL for a code: cache first, database on a miss."""
    cached = await redis.get(code)

    if cached:
        return cached

    link = await find_link_by_code(code, conn)

    if link is None:
        raise UrlNotFound(f"Link with code '{code}' not found.")

    await redis.set(code, link["long_url"], ex=settings.cache_ttl_seconds)

    return link["long_url"]


async def create_new_link(url: str, campaign_id: str, conn, redis) -> dict:
    new_id = await next_id(conn)
    code = get_b62_code(new_id)
    link = await create_link(new_id, campaign_id, code, url, conn)

    await redis.set(code, link["long_url"], ex=settings.cache_ttl_seconds)

    return link

async def record_click(code: str, redis) -> None:
    """
    Publish a click event to the Redis stream for the worker.

    A failure here must not break the redirect: availability of the redirect
    matters more than an exact count, so the error is logged and swallowed.
    """
    try:
        await redis.xadd(CLICKS_STREAM, {"code": code}, maxlen=CLICKS_STREAM_MAXLEN, approximate=True)
    except Exception:
        log.exception("failed to publish click for %s", code)


async def get_link_stats(code: str, conn) -> dict:
    try:
        link_id = decode_b62_code(code)
    except InvalidCode:
        raise UrlNotFound(f"Link with code '{code}' not found.")

    stats = await get_stats(link_id, conn)

    if stats is None:
        raise UrlNotFound(f"Link with code '{code}' not found.")

    return stats
