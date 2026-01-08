from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON
from sqlalchemy.sql import func
from .database import Base

class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    arxiv_id = Column(String, unique=True, index=True)
    title = Column(String, index=True)
    authors = Column(String)  # Comma separated or JSON string
    published_date = Column(DateTime)
    summary = Column(Text)
    url = Column(String)
    
    # Metadata
    source = Column(String, default="arxiv")
    is_relevant = Column(Boolean, default=None)  # True/False after LLM filter
    relevance_score = Column(Integer, default=0) # 0-100
    relevance_reason = Column(Text)
    
    # Content
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Deep Research
    deep_research_content = Column(Text, nullable=True) # Markdown content
    is_deep_researched = Column(Boolean, default=False)

class Setting(Base):
    __tablename__ = "settings"

    key = Column(String, primary_key=True, index=True)
    value = Column(String)
    description = Column(String)
