from redis.asyncio import Redis
from fastapi import Request


def create_redis_client(url: str, **kwargs) -> Redis:
    return Redis.from_url(url, decode_responses=True, **kwargs)


def get_redis(request: Request) -> Redis:
    return request.app.state.redis
