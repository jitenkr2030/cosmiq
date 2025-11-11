from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import date


class JournalEntryBase(BaseModel):
    title: str
    content: str
    entry_date: Optional[date] = None
    mood: Optional[str] = None
    tags: Optional[List[str]] = []
    astrological_context: Optional[Dict[str, Any]] = None


class JournalEntryCreate(JournalEntryBase):
    pass


class JournalEntryUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    entry_date: Optional[date] = None
    mood: Optional[str] = None
    tags: Optional[List[str]] = None
    astrological_context: Optional[Dict[str, Any]] = None


class JournalEntryResponse(JournalEntryBase):
    id: int
    user_id: int
    chart_id: Optional[int] = None
    analysis: Optional[Dict[str, Any]] = None
    created_at: str
    updated_at: str
    
    class Config:
        from_attributes = True


class JournalAnalytics(BaseModel):
    total_entries: int
    mood_distribution: Dict[str, int]
    common_themes: List[Dict[str, Any]]
    entry_frequency: Dict[str, int]