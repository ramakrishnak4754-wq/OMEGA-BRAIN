import httpx, asyncio
from ..config import settings
from ..adapters.public_adapters import WikipediaAdapter, GoogleSearchAdapter, YouTubeAdapter, NasaAdapter, SketchfabAdapter, ConfigRequiredAdapter

class SourceRegistry:
    def __init__(self):
        self.client=httpx.AsyncClient(headers={'User-Agent':'ATMONScienceLab/1.0 (educational discovery)'},follow_redirects=False)
        self._last_called={}
        self._locks={}
        t=settings.crawler_timeout_seconds
        self.adapters=[WikipediaAdapter(self.client,t),GoogleSearchAdapter(self.client,t,settings.google_search_api_key,settings.google_search_engine_id),ConfigRequiredAdapter(self.client,t,'NCERT','https://ncert.nic.in/'),ConfigRequiredAdapter(self.client,t,'Science Buddies','https://www.sciencebuddies.org/'),YouTubeAdapter(self.client,t,settings.youtube_api_key),ConfigRequiredAdapter(self.client,t,'Khan Academy','https://www.khanacademy.org/'),ConfigRequiredAdapter(self.client,t,'Vedantu','https://www.vedantu.com/'),ConfigRequiredAdapter(self.client,t,"BYJU'S",'https://byjus.com/'),ConfigRequiredAdapter(self.client,t,'Britannica','https://www.britannica.com/'),NasaAdapter(self.client,t),ConfigRequiredAdapter(self.client,t,'National Geographic','https://www.nationalgeographic.com/'),SketchfabAdapter(self.client,t,settings.sketchfab_api_key)]
        if not settings.wikipedia_enabled:self.adapters[0].enabled=False;self.adapters[0].status='disabled'
        if not settings.nasa_enabled:self.adapters[9].enabled=False;self.adapters[9].status='disabled'
    async def _safe_search(self,adapter,query,limit):
        lock=self._locks.setdefault(adapter.name,asyncio.Lock())
        async with lock:
            wait=max(0,0.5-(asyncio.get_running_loop().time()-self._last_called.get(adapter.name,0)))
            if wait: await asyncio.sleep(wait)
            self._last_called[adapter.name]=asyncio.get_running_loop().time()
        for attempt in range(2):
            try:
                return await adapter.search(query,limit)
            except (httpx.TimeoutException,httpx.TransportError):
                if attempt: return []
                await asyncio.sleep(.25 * (2 ** attempt))
            except Exception:
                return []
        return []
    async def search(self,query,limit=5):
        sem=asyncio.Semaphore(max(1,min(settings.crawler_max_concurrency,5)))
        async def run(a):
            if not settings.crawler_enabled or not a.enabled:return []
            async with sem:return await self._safe_search(a,query,limit)
        batches=await asyncio.gather(*(run(a) for a in self.adapters))
        seen=set();results=[]
        terms=[t for t in query.lower().split() if len(t)>1]
        for batch in batches:
            for x in batch:
                key=x['source_url'].rstrip('/').lower()
                if key not in seen:
                    seen.add(key)
                    title=x.get('title','').lower(); description=x.get('description','').lower()
                    hits=sum(2 if t in title else 1 if t in description else 0 for t in terms)
                    x['relevance_score']=round(min(1.0,hits/max(1,len(terms)*2)),3)
                    results.append(x)
        results.sort(key=lambda x:x['relevance_score'],reverse=True)
        return results
    def status(self):return [{'name':a.name,'enabled':a.enabled and settings.crawler_enabled,'status':a.status if settings.crawler_enabled else 'disabled','base_url':getattr(a,'base_url',None)} for a in self.adapters]
    async def close(self):await self.client.aclose()
