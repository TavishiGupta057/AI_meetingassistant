"""SQLAlchemy database models for AI Meeting Assistant"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey, Enum, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class MeetingStatus(str, enum.Enum):
    """Status of a meeting"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ActionItemStatus(str, enum.Enum):
    """Status of an action item"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Meeting(Base):
    """Meeting metadata"""
    __tablename__ = "meetings"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=True)
    date = Column(DateTime, default=datetime.utcnow, index=True)
    duration_seconds = Column(Integer)
    participants = Column(JSON, default={})  # List of participant names
    
    # File information
    file_path = Column(String(512))
    file_name = Column(String(255))
    file_size_mb = Column(Float)
    file_format = Column(String(10))  # mp3, wav, mp4, etc.
    
    # Processing status
    status = Column(String(20), default=MeetingStatus.PENDING, index=True)
    error_message = Column(Text, nullable=True)
    
    # Processed content
    raw_transcript = Column(Text, nullable=True)
    cleaned_transcript = Column(Text, nullable=True)
    
    # Summaries
    executive_summary = Column(Text, nullable=True)
    detailed_summary = Column(Text, nullable=True)
    
    # Analysis
    sentiment = Column(String(50), nullable=True)
    sentiment_confidence = Column(Float, nullable=True)
    topics = Column(JSON, default=[])  # List of extracted topics
    key_points = Column(JSON, default=[])  # List of key discussion points
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transcripts = relationship("Transcript", back_populates="meeting", cascade="all, delete-orphan")
    action_items = relationship("ActionItem", back_populates="meeting", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="meeting", cascade="all, delete-orphan")
    risks = relationship("Risk", back_populates="meeting", cascade="all, delete-orphan")
    embeddings = relationship("Embedding", back_populates="meeting", cascade="all, delete-orphan")


class Transcript(Base):
    """Meeting transcript segments with speaker information"""
    __tablename__ = "transcripts"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), index=True)
    
    speaker_id = Column(String(50), nullable=True)  # Speaker ID from diarization
    speaker_name = Column(String(255), nullable=True)  # Manual name assignment
    
    timestamp_start = Column(Float)  # Start time in seconds
    timestamp_end = Column(Float)  # End time in seconds
    text = Column(Text)
    
    # Cleaning
    cleaned_text = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)  # Confidence from Whisper
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting = relationship("Meeting", back_populates="transcripts")
    embeddings = relationship("Embedding", back_populates="transcript")


class ActionItem(Base):
    """Extracted action items from meetings"""
    __tablename__ = "action_items"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), index=True)
    
    task = Column(Text)
    owner = Column(String(255), nullable=True)
    deadline = Column(DateTime, nullable=True)
    priority = Column(String(20), default="medium")  # low, medium, high, critical
    status = Column(String(20), default=ActionItemStatus.PENDING, index=True)
    
    description = Column(Text, nullable=True)
    transcript_reference = Column(Integer, ForeignKey("transcripts.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    meeting = relationship("Meeting", back_populates="action_items")


class Decision(Base):
    """Extracted decisions from meetings"""
    __tablename__ = "decisions"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), index=True)
    
    decision = Column(Text)
    description = Column(Text, nullable=True)
    impact = Column(String(50), nullable=True)  # high, medium, low
    transcript_reference = Column(Integer, ForeignKey("transcripts.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting = relationship("Meeting", back_populates="decisions")


class Risk(Base):
    """Identified risks and blockers from meetings"""
    __tablename__ = "risks"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), index=True)
    
    risk = Column(Text)
    severity = Column(String(20), default="medium")  # low, medium, high, critical
    mitigation = Column(Text, nullable=True)
    owner = Column(String(255), nullable=True)
    transcript_reference = Column(Integer, ForeignKey("transcripts.id"), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting = relationship("Meeting", back_populates="risks")


class Embedding(Base):
    """Vector embeddings for RAG retrieval"""
    __tablename__ = "embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), index=True)
    transcript_id = Column(Integer, ForeignKey("transcripts.id"), nullable=True)
    
    text_chunk = Column(Text)  # Original text
    embedding_vector = Column(JSON)  # Embedding as list
    faiss_index_id = Column(Integer, nullable=True)  # Index in FAISS
    
    chunk_type = Column(String(50))  # "transcript", "summary", "action_item", "decision", "risk"
    metadata = Column(JSON, default={})  # Additional metadata
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    meeting = relationship("Meeting", back_populates="embeddings")
    transcript = relationship("Transcript", back_populates="embeddings")
