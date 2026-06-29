"""File handling utilities for meeting uploads"""
import os
import shutil
from fastapi import UploadFile
from pathlib import Path
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


def validate_audio_file(file: UploadFile) -> str:
    """
    Validate uploaded file
    
    Args:
        file: UploadFile object
        
    Returns:
        file_ext: File extension
        
    Raises:
        ValueError: If file is invalid
    """
    filename = file.filename.lower()
    
    # Get file extension
    file_ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
    
    # Check if format is allowed
    allowed_formats = settings.ALLOWED_AUDIO_FORMATS + settings.ALLOWED_VIDEO_FORMATS
    if file_ext not in allowed_formats:
        raise ValueError(
            f"File format '{file_ext}' not allowed. "
            f"Supported formats: {', '.join(allowed_formats)}"
        )
    
    # Check file size
    if file.size and file.size > (settings.MAX_FILE_SIZE_MB * 1024 * 1024):
        raise ValueError(
            f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
        )
    
    logger.info(f"✓ File validation passed: {filename} ({file_ext})")
    return file_ext


async def save_upload_file(file: UploadFile) -> str:
    """
    Save uploaded file to disk
    
    Args:
        file: UploadFile object
        
    Returns:
        file_path: Full path to saved file
    """
    # Create upload directory if it doesn't exist
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    filename = file.filename
    file_path = upload_dir / filename
    
    # If file exists, append timestamp
    if file_path.exists():
        import time
        name, ext = filename.rsplit(".", 1)
        filename = f"{name}_{int(time.time())}.{ext}"
        file_path = upload_dir / filename
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            contents = await file.read()
            buffer.write(contents)
        
        logger.info(f"✓ File saved: {file_path}")
        return str(file_path)
    
    except Exception as e:
        logger.error(f"✗ Error saving file: {e}")
        raise


def get_audio_duration(file_path: str) -> float:
    """
    Get audio/video duration in seconds
    
    Args:
        file_path: Path to audio/video file
        
    Returns:
        duration: Duration in seconds
    """
    try:
        import librosa
        # Load audio file with librosa
        y, sr = librosa.load(file_path, sr=None)
        duration = librosa.get_duration(y=y, sr=sr)
        logger.info(f"Audio duration: {duration} seconds")
        return duration
    except Exception as e:
        logger.warning(f"Could not determine audio duration: {e}")
        return 0.0


def cleanup_temp_files(directory: str):
    """
    Cleanup temporary files in directory
    
    Args:
        directory: Directory path
    """
    try:
        if os.path.exists(directory):
            shutil.rmtree(directory)
            logger.info(f"Cleaned up temporary files: {directory}")
    except Exception as e:
        logger.error(f"Error cleaning up temporary files: {e}")
