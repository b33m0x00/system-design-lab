from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from fastapi import Request


def create_pool(url: str) -> AsyncConnectionPool:
    return AsyncConnectionPool(
        url, min_size=2, max_size=10, open=False, kwargs={"row_factory": dict_row}
    )


async def get_conn(request: Request):
    pool: AsyncConnectionPool = request.app.state.db_pool
    
    async with pool.connection() as conn:
        yield conn
