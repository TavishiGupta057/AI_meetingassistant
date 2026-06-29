"""Pydantic schemas for API request/response validation"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum


# Enums
class MeetingStatusEnum(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ActionItemStatusEnum(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


# Transcript Schemas
class TranscriptSegment(BaseModel):
    speaker_id: Optional[str] = None
    speaker_name: Optional[str] = None
    timestamp_start: float
    timestamp_end: float
    text: str
    cleaned_text: Optional[str] = None
    confidence: Optional[float] = None
    
    class Config:
        from_attributes = True


class TranscriptResponse(TranscriptSegment):
    id: int
    meeting_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Action Item Schemas
class ActionItemCreate(BaseModel):
    task: str
    owner: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: str = "medium"
    description: Optional[str] = None


class ActionItemUpdate(BaseModel):
    status: Optional[str] = None
    owner: Optional[str] = None
    deadline: Optional[datetime] = None
    priority: Optional[str] = None


class ActionItemResponse(ActionItemCreate):
    id: int
    meeting_id: int
    status: str
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Decision Schemas
class DecisionCreate(BaseModel):
    decision: str
    description: Optional[str] = None
    impact: Optional[str] = None


class DecisionResponse(DecisionCreate):
    id: int
    meeting_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Risk Schemas
class RiskCreate(BaseModel):
    risk: str
    severity: str = "medium"
    mitigation: Optional[str] = None
    owner: Optional[str] = None


class RiskResponse(RiskCreate):
    id: int
    meeting_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Meeting Schemas
class MeetingCreate(BaseModel):
    title: Optional[str] = None
    participants: Optional[List[str]] = []


class MeetingUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None


class MeetingResponse(BaseModel):
    id: int
    title: Optional[str]
    date: datetime
    duration_seconds: int
    participants: List[str]
    file_name: str
    file_format: str
    file_size_mb: float
    status: str
    error_message: Optional[str]
    executive_summary: Optional[str]
    detailed_summary: Optional[str]
    sentiment: Optional[str]
    sentiment_confidence: Optional[float]
    topics: List[str]
    key_points: List[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MeetingDetailResponse(MeetingResponse):
    raw_transcript: Optional[str]
    cleaned_transcript: Optional[str]
    transcripts: List[TranscriptResponse] = []
    action_items: List[ActionItemResponse] = []
    decisions: List[DecisionResponse] = []
    risks: List[RiskResponse] = []


# Embedding Schemas
class EmbeddingCreate(BaseModel):
    text_chunk: str
    chunk_type: str
    metadata: Optional[Dict[str, Any]] = {}


class EmbeddingResponse(EmbeddingCreate):
    id: int
    meeting_id: int
    faiss_index_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


# RAG & Chat Schemas
class ChatQuery(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    meeting_id: Optional[int] = None  # Filter by specific meeting
    top_k: int = Field(default=5, ge=1, le=20)


class RetrievalResult(BaseModel):
    text: str
    meeting_id: int
    speaker_name: Optional[str]
    timestamp: Optional[float]
    similarity_score: float
    metadata: Dict[str, Any]


class ChatResponse(BaseModel):
    query: str
    answer: str
    sources: List[RetrievalResult]
    confidence: float


# Health Check
class HealthResponse(BaseModel):
    status: str
    database: str
    message: str
