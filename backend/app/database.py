import asyncio
from datetime import datetime, timezone

try:
    from motor.motor_asyncio import AsyncIOMotorClient
except ImportError:
    AsyncIOMotorClient = None
from .config import settings

client = None
db = None
db_error = None

async def configure_search_history_ttl(database_handle, now=None):
    """Remove non-expiring legacy rows and configure MongoDB's 30-minute TTL field."""
    now = now or datetime.now(timezone.utc)
    await database_handle.search_history.delete_many({
        '$or': [
            {'expires_at': {'$exists': False}},
            {'expires_at': {'$lte': now}},
        ]
    })
    await database_handle.search_history.create_index('expires_at', expireAfterSeconds=0)


async def connect_db():
    global client, db, db_error
    if not settings.mongodb_uri:
        db = None
        return
    if AsyncIOMotorClient is None:
        db_error = "Motor is not installed. Run pip install -r requirements.txt."
        db = None
        return
    for attempt in range(5):
        try:
            client = AsyncIOMotorClient(settings.mongodb_uri, serverSelectionTimeoutMS=3000)
            await client.admin.command("ping")
            db = client[settings.database_name]
            await db.activities.create_index("slug", unique=True)
            await db.activities.create_index([("title", "text"), ("topic", "text"), ("description", "text"), ("tags", "text")])
            await db.activities.create_index("subject")
            await db.activities.create_index("difficulty")
            await db.discovery_cache.create_index("expires_at", expireAfterSeconds=0)
            # Search history is strictly short-lived; MongoDB TTL remains authoritative.
            await configure_search_history_ttl(db)
            db_error = None
            return
        except Exception as exc:
            db_error = str(exc)
            db = None
            if client:
                client.close()
                client = None
            if attempt < 4:
                await asyncio.sleep(0.5 * (2 ** attempt))

async def close_db():
    global client
    if client:
        client.close()
        client = None
