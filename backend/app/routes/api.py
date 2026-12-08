from fastapi import APIRouter, HTTPException, Query, Request
from datetime import datetime, timezone, timedelta
from ..services.activity_service import list_activities,get_activity,search_local
from .. import database
from ..seed.data import ACTIVITIES
from ..config import settings

router=APIRouter(prefix='/api')

async def record_search(query: str, result_count: int):
    """Persist only short-lived search metadata; never add it to activities."""
    if database.db is None:
        return
    now = datetime.now(timezone.utc)
    await database.db.search_history.insert_one({
        'query': query,
        'normalized_query': ' '.join(query.lower().split()),
        'result_count': result_count,
        'created_at': now,
        'expires_at': now + timedelta(minutes=30),
    })

@router.get('/health')
async def health():
    return {'status':'ok' if database.db is not None or not settings.mongodb_uri else 'degraded','database':'connected' if database.db is not None else ('unavailable' if settings.mongodb_uri else 'not_configured'),'storage_mode':'mongodb' if database.db is not None else 'bundled_catalog','database_error':database.db_error}

@router.get('/activities')
async def activities(subject:str|None=None,difficulty:str|None=None,skip:int=Query(0,ge=0),limit:int=Query(24,ge=1,le=100)):
    rows,total=await list_activities(subject,difficulty,skip,limit); return {'items':rows,'total':total,'skip':skip,'limit':limit}

@router.get('/activities/search')
async def activity_search(q:str=Query(...,min_length=1,max_length=120),subject:str|None=None,difficulty:str|None=None,skip:int=Query(0,ge=0),limit:int=Query(24,ge=1,le=100)):
    rows,total=await search_local(q.strip(),subject,difficulty,skip,limit)
    await record_search(q.strip(), total)
    return {'query':q,'items':rows,'total':total}

@router.get('/activities/{slug}/related')
async def related_activities(slug:str,limit:int=Query(3,ge=1,le=8)):
    current=await get_activity(slug)
    if not current: raise HTTPException(404,'Activity not found')
    tags=current.get('tags',[])
    if database.db is not None:
        rows=await database.db.activities.find({'slug':{'$ne':slug},'$or':[{'tags':{'$in':tags}},{'subject':current.get('subject')}]},{'_id':0}).limit(limit).to_list(limit)
    else:
        candidates=[x for x in ACTIVITIES if x['slug']!=slug]
        candidates.sort(key=lambda x:len(set(tags)&set(x.get('tags',[]))),reverse=True)
        rows=candidates[:limit]
    return {'items':rows}

@router.get('/activities/{slug}')
async def activity_detail(slug:str):
    item=await get_activity(slug)
    if not item:raise HTTPException(404,'Activity not found')
    return item

@router.get('/search/history')
async def search_history(limit: int = Query(10, ge=1, le=50)):
    if database.db is None:
        return {'items': [], 'storage': 'unavailable' if settings.mongodb_uri else 'not_configured'}
    now = datetime.now(timezone.utc)
    # Filter by expires_at explicitly; TTL monitor deletion is asynchronous.
    rows = await database.db.search_history.find(
        {'expires_at': {'$gt': now}},
        {'_id': 0, 'query': 1, 'created_at': 1, 'expires_at': 1, 'result_count': 1},
    ).sort('created_at', -1).limit(limit).to_list(limit)
    return {'items': rows, 'storage': 'mongodb'}

@router.delete('/search/history')
async def clear_search_history():
    if database.db is None:
        return {'deleted_count': 0, 'storage': 'not_configured'}
    result = await database.db.search_history.delete_many({})
    return {'deleted_count': result.deleted_count, 'storage': 'mongodb'}

@router.get('/search')
async def search(q:str=Query(...,min_length=1,max_length=120),subject:str|None=None,difficulty:str|None=None,request:Request=None):
    q=q.strip(); local,total=await search_local(q,subject,difficulty,0,24)
    await record_search(q, total)
    return {'query':q,'normalized_query':' '.join(q.lower().split()),'items':local,'total':total,'discovery':'local_catalog','message':None if local else 'No matching local activities. Try a broader science term or explore source discovery.'}

@router.get('/search/sources')
async def source_search(q:str=Query(...,min_length=1,max_length=120),request:Request=None,limit:int=5):
    registry=request.app.state.sources
    cache_key=q.lower().strip()
    if database.db is not None:
        cached=await database.db.discovery_cache.find_one({'cache_key':cache_key,'expires_at':{'$gt':datetime.now(timezone.utc)}},{'_id':0})
        if cached:
            return {'query':q,'items':cached.get('results',[])[:min(max(limit,1),10)],'sources':registry.status(),'cached':True,'message':None}
    results=await registry.search(q.strip(),min(max(limit,1),10))
    if database.db is not None:
        await database.db.discovery_cache.update_one({'cache_key':cache_key},{'$set':{'cache_key':cache_key,'query':q,'results':results,'source_names':list({x['source_name'] for x in results}),'expires_at':datetime.now(timezone.utc)+timedelta(seconds=settings.search_cache_ttl_seconds),'created_at':datetime.now(timezone.utc)}},upsert=True)
    return {'query':q,'items':results,'sources':registry.status(),'cached':False,'message':None if results else 'No external results were returned. Some providers require API credentials or do not offer an automated public search API.'}

@router.post('/search/refresh')
async def refresh_search(q:str=Query(...,min_length=1,max_length=120),request:Request=None):
    results=await request.app.state.sources.search(q.strip(),5)
    if database.db is not None and results:
        await database.db.discovery_cache.update_one({'cache_key':q.lower().strip()},{'$set':{'cache_key':q.lower().strip(),'query':q,'results':results,'source_names':list({x['source_name'] for x in results}),'expires_at':datetime.now(timezone.utc)+timedelta(seconds=settings.search_cache_ttl_seconds),'created_at':datetime.now(timezone.utc)}},upsert=True)
    return {'query':q,'items':results,'persisted':database.db is not None}

@router.get('/categories')
async def categories():
    names=['Physics','Chemistry','Biology','Earth Science','Astronomy','Environmental Science']
    counts={}
    for n in names:
        counts[n]=await database.db.activities.count_documents({'subject':n}) if database.db is not None else sum(1 for x in ACTIVITIES if x['subject']==n)
    return [{'name':n,'count':counts[n]} for n in names]

@router.get('/sources')
async def sources(request:Request):return request.app.state.sources.status()

@router.get('/simulations')
async def simulations():return [{'simulation_type':'electric-circuit','title':'Electric Bulb Circuit','description':'Connect a battery, bulb, wires and switch to explore a complete circuit.'},{'simulation_type':'pendulum','title':'Pendulum Motion','description':'Explore periodic motion and pendulum length.'}]

@router.get('/simulations/{simulation_type}')
async def simulation(simulation_type:str):
    if simulation_type!='electric-circuit':raise HTTPException(404,'Simulation configuration not found')
    return {'simulation_type':'electric-circuit','title':'Electric Bulb Circuit','default_state':{'powerOn':False,'powerLevel':50,'wireAConnected':True,'wireBConnected':True,'switchClosed':False},'configuration':{'brightness_model':'powerLevel / 100 when circuitComplete','circuit_complete':'powerOn && wireAConnected && wireBConnected && switchClosed'}}
