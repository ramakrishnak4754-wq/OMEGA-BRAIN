from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import connect_db,close_db
from . import database
from .routes.api import router
from .services.source_registry import SourceRegistry
from .seed.data import ACTIVITIES

@asynccontextmanager
async def lifespan(app:FastAPI):
    await connect_db()
    app.state.sources=SourceRegistry()
    if database.db is not None:
        for item in ACTIVITIES:
            await database.db.activities.update_one({'slug':item['slug']},{'$setOnInsert':item},upsert=True)
        await database.db.sources.create_index('name',unique=True)
        await database.db.search_history.create_index('created_at')
        await database.db.discovery_cache.create_index('cache_key',unique=True)
        await database.db.simulation_configs.create_index('simulation_type',unique=True)
        await database.db.simulation_configs.update_one({'simulation_type':'electric-circuit'},{'$set':{'simulation_type':'electric-circuit','title':'Electric Bulb Circuit','description':'Connect a battery, bulb, wires and switch to explore a complete circuit.','default_state':{'powerOn':False,'powerLevel':50,'wireAConnected':True,'wireBConnected':True,'switchClosed':False},'configuration':{'circuit_complete':'powerOn && wireAConnected && wireBConnected && switchClosed','brightness':'powerLevel / 100 when complete'},'updated_at':__import__('datetime').datetime.now(__import__('datetime').timezone.utc)}},upsert=True)
        for s in app.state.sources.status():
            await database.db.sources.update_one({'name':s['name']},{'$set':{**s,'adapter_type':'api_or_link','requires_api_key':s['status']=='configuration-required','last_checked':None,'configuration_notes':'Uses permitted API or link-first discovery; no unauthorized scraping.'}},upsert=True)
    yield
    await app.state.sources.close(); await close_db()

app=FastAPI(title='ATMON Science Lab API',version='1.0.0',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=[settings.frontend_url,'http://localhost:5173'],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
app.include_router(router)
@app.get('/')
async def root():return {'name':'ATMON Science Lab','tagline':'Discover Science. Explore Experiments. Understand the Universe.','docs':'/docs'}
