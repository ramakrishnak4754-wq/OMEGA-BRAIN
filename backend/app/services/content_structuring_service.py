"""Deterministic source-to-activity mapper.

This service deliberately does not invent missing experimental steps or observations.
Callers must provide verified fields; absent fields remain empty and can be shown as
unavailable by the UI. Full article text is never stored here.
"""
from datetime import datetime, timezone
from ..schemas.activity_schema import ScienceActivity, SourceReference

UNAVAILABLE = "Not available in the verified source material."

def structure_activity(payload: dict, references: list[dict] | None = None) -> ScienceActivity:
    refs=[]
    for item in references or []:
        if item.get('source_name') and str(item.get('source_url','')).startswith('https://'):
            refs.append(SourceReference(source_name=item['source_name'],source_url=item['source_url'],retrieved_at=item.get('retrieved_at') or datetime.now(timezone.utc),attribution=item.get('attribution')))
    allowed={k:v for k,v in payload.items() if k in ScienceActivity.model_fields and k not in {'source_references','created_at','updated_at','id'}}
    now=datetime.now(timezone.utc)
    return ScienceActivity(**allowed,source_references=refs,created_at=now,updated_at=now)
