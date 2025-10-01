from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Note(BaseModel):
    id: Optional[str] = None
    title: str
    url: str
    summary: str
    tags: List[str] = []
    created_at: Optional[datetime] = None
    embedding: Optional[List[float]] = None

class NoteCreate(BaseModel):
    url: str

class NoteResponse(BaseModel):
    id: str
    title: str
    url: str
    summary: str
    tags: List[str]
    created_at: datetime

class ChatQuery(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[NoteResponse]
    
class SummarizeResponse(BaseModel):
    id: str
    title: str
    summary: str
    tags: List[str]
    url: str
    created_at: datetime 