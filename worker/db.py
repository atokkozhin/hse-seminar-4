import asyncpg

async def connect(dsn: str) -> asyncpg.Connection:
    return await asyncpg.connect(dsn)

async def ensure_idempotency(conn: asyncpg.Connection, event_id: str) -> bool:

    result = await conn.execute(
        "INSERT INTO processed_events(event_id) VALUES($1) ON CONFLICT DO NOTHING",
        event_id,
    )
    return not result.endswith("0")

async def write_like(conn: asyncpg.Connection, user_id: int, item_id: int) -> None:
    await conn.execute(
        "INSERT INTO likes(user_id, item_id) VALUES($1, $2) ON CONFLICT DO NOTHING",
        user_id, item_id
    )
