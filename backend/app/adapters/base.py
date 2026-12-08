from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

class ScienceSourceAdapter(ABC):
    name: str
    enabled: bool = False
    status: str = 'configuration-required'
    def __init__(self, client, timeout: int = 10):
        self.client, self.timeout = client, timeout
    @abstractmethod
    async def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]: ...
    def result(self, title, description, url, content_type='article', thumbnail_url=None):
        return {'title':title,'description':description or '', 'subject':'General Science','source_name':self.name,'source_url':url,'content_type':content_type,'thumbnail_url':thumbnail_url,'relevance_score':0.0,'retrieved_at':datetime.now(timezone.utc)}


def validate_json_response(response, max_bytes: int = 2_000_000):
    if len(response.content) > max_bytes:
        raise ValueError('Source response exceeded the configured size limit.')
    if 'json' not in response.headers.get('content-type','').lower():
        raise ValueError('Source returned an unexpected content type.')
    return response.json()
