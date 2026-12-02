import socket
from contextlib import asynccontextmanager
from fastapi import FastAPI
from .config import settings
from .db import create_pool
from .cache import create_redis_client
from .routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_pool = create_pool(settings.database_url)

    await app.state.db_pool.open()

    app.state.redis = create_redis_client(settings.redis_url)
    
    yield

    await app.state.redis.aclose()
    await app.state.db_pool.close()


app = FastAPI(title="URL Shortener", description="A simple URL shortening service", version="1.0.0", lifespan=lifespan)



@app.get("/health", tags=["Ops"])
async def health():
    return {"status": "ok", "host": socket.gethostname()}


app.include_router(router, tags=["URL Shortener"])
