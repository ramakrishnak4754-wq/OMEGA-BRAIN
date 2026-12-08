from pydantic import BaseModel, Field, HttpUrl
from typing import Literal
from datetime import datetime

class SourceReference(BaseModel):
    source_name: str
    source_url: str
    retrieved_at: datetime | None = None
    attribution: str | None = None

class ScienceActivity(BaseModel):
    id: str | None = None
    title: str
    slug: str
    subject: str
    topic: str
    difficulty: Literal['Beginner','Intermediate','Advanced'] = 'Beginner'
    duration_minutes: int = 15
    description: str = ''
    aim: str = ''
    materials: list[str] = Field(default_factory=list)
    procedure: list[str] = Field(default_factory=list)
    observations: list[str] = Field(default_factory=list)
    conclusion: str = ''
    simple_explanation: dict[str,str] = Field(default_factory=dict)
    scientific_principle: str = ''
    applications: list[str] = Field(default_factory=list)
    safety_notes: list[str] = Field(default_factory=list)
    diagram_url: str | None = None
    video_url: str | None = None
    model_url: str | None = None
    simulation_type: str | None = None
    source_references: list[SourceReference] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    language: list[str] = Field(default_factory=lambda: ['en','te'])
    created_at: datetime | None = None
    updated_at: datetime | None = None

class SearchResult(BaseModel):
    title: str
    description: str = ''
    subject: str = 'General Science'
    source_name: str
    source_url: str
    content_type: Literal['article','video','diagram','model','activity'] = 'article'
    thumbnail_url: str | None = None
    relevance_score: float = 0.0
    retrieved_at: datetime | None = None
