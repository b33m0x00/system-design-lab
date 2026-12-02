async def find_link_by_code(code: str, conn) -> dict | None:
    """
    Find a link by its code in the database.

    Args:
        code (str): The code of the link to find.
        conn: The database connection.

    Returns:
        dict | None: A dictionary containing the link data if found, otherwise None.
    """
    query = "SELECT * FROM short_links WHERE code = %s"
    cur = await conn.execute(query, (code,))

    return await cur.fetchone()


async def create_link(id: int, campaign_id: str, code: str, url: str, conn) -> dict:
    """
    Create a new link in the database.

    Args:
        id (int): The ID for the new link.
        campaign_id (str): The campaign ID for the new link.
        code (str): The code for the new link.
        url (str): The URL for the new link.
        conn: The database connection.

    Returns:
        dict: A dictionary containing the newly created link data.
    """
    query = "INSERT INTO short_links (id, campaign_id, code, long_url) VALUES (%s, %s, %s, %s) RETURNING *"
    cur = await conn.execute(query, (id, campaign_id, code, url))

    return await cur.fetchone()


async def next_id(conn) -> int:
    """
    Get the next available ID for a new link in the database.

    Args:
        conn: The database connection.

    Returns:
        int: The next available ID.
    """
    cur = await conn.execute("SELECT nextval('short_link_id_seq')")
    row = await cur.fetchone()

    return row["nextval"]

async def get_stats(link_id: int, conn) -> dict | None:
    """
    Click stats for a link.

    Returns None if the link does not exist; clicks is 0 and updated_at is None
    if the link exists but no click was counted yet.
    """
    query = """
        SELECT l.code, COALESCE(s.clicks, 0) AS clicks, s.updated_at
        FROM short_links l
        LEFT JOIN link_stats s ON s.short_link_id = l.id
        WHERE l.id = %s
    """
    cur = await conn.execute(query, (link_id,))

    return await cur.fetchone()


async def add_clicks(counts: dict[int, int], conn) -> None:
    """
    Add click counts per link id in one round trip per link (upsert).

    Ids that do not exist in short_links are skipped instead of failing the batch.
    """
    query = """
        INSERT INTO link_stats (short_link_id, clicks)
        SELECT id, %s FROM short_links WHERE id = %s
        ON CONFLICT (short_link_id)
        DO UPDATE SET clicks = link_stats.clicks + EXCLUDED.clicks, updated_at = now()
    """
    async with conn.cursor() as cur:
        await cur.executemany(query, [(n, link_id) for link_id, n in counts.items()])
