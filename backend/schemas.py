from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PaperBase(BaseModel):
    arxiv_id: str
    title: str
    summary: str
    url: str
    source: str
    published_date: datetime

class Paper(PaperBase):
    id: int
    authors: str
    is_relevant: Optional[bool] = None
    relevance_score: int
    relevance_reason: Optional[str] = None
    is_deep_researched: bool
    deep_research_content: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class SettingUpdate(BaseModel):
    key: str
    value: str

class ManualTrigger(BaseModel):
    task: str # 'pipeline'
