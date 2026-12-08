from .base import ScienceSourceAdapter, validate_json_response

class WikipediaAdapter(ScienceSourceAdapter):
    name='Wikipedia'; enabled=True; status='ready'
    async def search(self, query, limit=10):
        r=await self.client.get('https://en.wikipedia.org/w/api.php',params={'action':'query','list':'search','srsearch':query,'format':'json','srlimit':min(limit,10)},timeout=self.timeout)
        r.raise_for_status(); data=validate_json_response(r); out=[]
        for x in data.get('query',{}).get('search',[]):
            title=x.get('title',''); url='https://en.wikipedia.org/wiki/'+title.replace(' ','_')
            out.append(self.result(title, x.get('snippet','').replace('<span class="searchmatch">','').replace('</span>',''), url))
        return out

class GoogleSearchAdapter(ScienceSourceAdapter):
    name='Google Search'; status='configuration-required'
    def __init__(self, client, timeout, key='', engine=''):
        super().__init__(client,timeout); self.key=key; self.engine=engine; self.enabled=bool(key and engine); self.status='ready' if self.enabled else 'configuration-required'
    async def search(self,query,limit=10):
        if not self.enabled: return []
        r=await self.client.get('https://www.googleapis.com/customsearch/v1',params={'key':self.key,'cx':self.engine,'q':query,'num':min(limit,10)},timeout=self.timeout); r.raise_for_status(); payload=validate_json_response(r)
        return [self.result(x.get('title',''),x.get('snippet',''),x.get('link','')) for x in payload.get('items',[]) if x.get('link','').startswith('https://')]

class YouTubeAdapter(ScienceSourceAdapter):
    name='YouTube'; status='configuration-required'
    def __init__(self,client,timeout,key=''):
        super().__init__(client,timeout); self.key=key; self.enabled=bool(key); self.status='ready' if self.enabled else 'configuration-required'
    async def search(self,query,limit=10):
        if not self.enabled:return []
        r=await self.client.get('https://www.googleapis.com/youtube/v3/search',params={'key':self.key,'part':'snippet','type':'video','q':query,'maxResults':min(limit,10)},timeout=self.timeout); r.raise_for_status(); out=[]; payload=validate_json_response(r)
        for x in payload.get('items',[]):
            vid=x.get('id',{}).get('videoId'); s=x.get('snippet',{})
            if vid: out.append(self.result(s.get('title',''),s.get('description',''),'https://www.youtube.com/watch?v='+vid,'video',s.get('thumbnails',{}).get('medium',{}).get('url')))
        return out

class NasaAdapter(ScienceSourceAdapter):
    name='NASA'; status='ready'; enabled=True
    async def search(self,query,limit=10):
        r=await self.client.get('https://images-api.nasa.gov/search',params={'q':query,'media_type':'image'},timeout=self.timeout); r.raise_for_status(); out=[]; payload=validate_json_response(r)
        for x in payload.get('collection',{}).get('items',[])[:limit]:
            d=(x.get('data') or [{}])[0]; links=x.get('links') or []; href=next((a.get('href') for a in links if a.get('rel')=='preview'),None)
            if d.get('nasa_id'): out.append(self.result(d.get('title','NASA resource'),d.get('description','')[:350],'https://images.nasa.gov/details/'+d['nasa_id'],'diagram',href))
        return out

class ConfigRequiredAdapter(ScienceSourceAdapter):
    def __init__(self,client,timeout,name,base_url): super().__init__(client,timeout); self.name=name; self.base_url=base_url
    async def search(self,query,limit=10): return []

class SketchfabAdapter(ScienceSourceAdapter):
    name='Sketchfab'; status='configuration-required'
    def __init__(self,client,timeout,key=''):
        super().__init__(client,timeout); self.key=key; self.enabled=bool(key); self.status='ready' if self.enabled else 'configuration-required'
    async def search(self,query,limit=10):
        if not self.enabled:return []
        r=await self.client.get('https://api.sketchfab.com/v3/search',params={'type':'models','q':query,'count':min(limit,10)},headers={'Authorization':f'Token {self.key}'},timeout=self.timeout);r.raise_for_status();out=[]; payload=validate_json_response(r)
        for x in payload.get('results',[]):
            if x.get('viewerUrl'):out.append(self.result(x.get('name','Sketchfab model'),x.get('description','')[:350],x['viewerUrl'],'model',(x.get('thumbnails',{}).get('images') or [{}])[0].get('url')))
        return out
