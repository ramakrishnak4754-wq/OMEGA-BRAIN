import asyncio
from app.database import connect_db,db,close_db
from app.seed.data import ACTIVITIES
async def main():
    await connect_db()
    if db is None: raise SystemExit('MongoDB is not configured or unavailable; no data was written.')
    await db.activities.create_index('slug',unique=True)
    for item in ACTIVITIES: await db.activities.update_one({'slug':item['slug']},{'$set':item},upsert=True)
    print(f'Upserted {len(ACTIVITIES)} activities (idempotent).')
    await close_db()
if __name__=='__main__':asyncio.run(main())
