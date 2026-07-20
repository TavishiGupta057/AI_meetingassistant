"""Main FastAPI application"""
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session
from datetime import datetime
import os
import logging

from config.settings import settings
from models import get_db, init_db
from models.database import Meeting, MeetingStatus
from backend.schemas import MeetingResponse, MeetingDetailResponse, HealthResponse, ChatQuery, ChatResponse
from backend.file_handler import validate_audio_file, save_upload_file
from backend.audio_processor import process_meeting_audio
from backend import intelligence_routes

# Setup logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    description="AI Meeting Assistant API"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include intelligence routes
app.include_router(intelligence_routes.router)


# Startup and Shutdown Events
@app.on_event("startup")
async def startup_event():
    """Initialize database and load models on startup"""
    logger.info("Starting up AI Meeting Assistant API")
    try:
        init_db()
        logger.info("✓ Database initialized")
    except Exception as e:
        logger.error(f"✗ Failed to initialize database: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Meeting Assistant API")


# Health Check Endpoint
@app.get("/health", response_model=HealthResponse)
async def health_check(db: Session = Depends(get_db)):
    """Check API health and database connectivity"""
    try:
        # Test database connection using a lightweight SQL expression
        db.execute(text("SELECT 1"))
        db_status = "healthy"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"
        raise HTTPException(status_code=503, detail="Database connection failed")
    
    return HealthResponse(
        status="healthy",
        database=db_status,
        message="AI Meeting Assistant API is running"
    )


# Meeting Endpoints
@app.post("/api/meetings/upload", response_model=MeetingResponse)
async def upload_meeting(
    file: UploadFile = File(...),
    title: str = None,
    background_tasks: BackgroundTasks = BackgroundTasks(),
    db: Session = Depends(get_db)
):
    """
    Upload a meeting audio/video file
    
    Supported formats:
    - Audio: MP3, WAV, M4A, FLAC
    - Video: MP4, AVI, MOV
    """
    try:
        # Validate file
        file_ext = validate_audio_file(file)
        logger.info(f"Uploading meeting file: {file.filename}")
        
        # Save file
        file_path = await save_upload_file(file)
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
        
        # Create meeting record in database
        meeting = Meeting(
            title=title or file.filename.rsplit(".", 1)[0],
            file_path=file_path,
            file_name=file.filename,
            file_size_mb=file_size_mb,
            file_format=file_ext,
            status=MeetingStatus.PENDING.value,
            date=datetime.utcnow(),
            duration_seconds=0  # Will be updated after processing
        )
        db.add(meeting)
        db.commit()
        db.refresh(meeting)
        
        logger.info(f"Meeting created with ID: {meeting.id}")
        
        # Queue background processing task
        background_tasks.add_task(
            process_meeting_audio,
            meeting_id=meeting.id,
            file_path=file_path
        )
        
        return MeetingResponse.model_validate(meeting)
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error uploading meeting: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload meeting")


@app.get("/api/meetings/{meeting_id}", response_model=MeetingDetailResponse)
async def get_meeting(
    meeting_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed meeting information"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return MeetingDetailResponse.model_validate(meeting)


@app.get("/api/meetings", response_model=list[MeetingResponse])
async def list_meetings(
    skip: int = 0,
    limit: int = 10,
    status: str = None,
    db: Session = Depends(get_db)
):
    """List all meetings with pagination"""
    query = db.query(Meeting).order_by(Meeting.date.desc())
    
    if status:
        query = query.filter(Meeting.status == status)
    
    meetings = query.offset(skip).limit(limit).all()
    return [MeetingResponse.model_validate(m) for m in meetings]


@app.delete("/api/meetings/{meeting_id}")
async def delete_meeting(
    meeting_id: int,
    db: Session = Depends(get_db)
):
    """Delete a meeting and all associated data"""
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    try:
        # Delete file
        if os.path.exists(meeting.file_path):
            os.remove(meeting.file_path)
        
        # Delete from database (cascade will delete related records)
        db.delete(meeting)
        db.commit()
        
        logger.info(f"Meeting {meeting_id} deleted")
        return {"message": "Meeting deleted successfully"}
    
    except Exception as e:
        logger.error(f"Error deleting meeting: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete meeting")


# Root endpoint
@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "name": "AI Meeting Assistant API",
        "version": settings.API_VERSION,
        "docs_url": "/docs",
        "health_check": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT
    )
