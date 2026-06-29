"""Audio processing pipeline with Whisper and Pyannote"""
import os
import logging
from datetime import datetime
from sqlalchemy.orm import Session
from models import SessionLocal
from models.database import Meeting, Transcript, MeetingStatus
from config.settings import settings
from backend.file_handler import get_audio_duration
from backend.whisper_handler import transcribe_audio
from backend.pyannote_handler import diarize_speakers
from backend.llm_handler import clean_transcript

logger = logging.getLogger(__name__)


def process_meeting_audio(meeting_id: int, file_path: str):
    """
    Main audio processing pipeline
    
    Args:
        meeting_id: ID of the meeting in database
        file_path: Path to audio/video file
    """
    db = SessionLocal()
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        if not meeting:
            logger.error(f"Meeting {meeting_id} not found")
            return
        
        # Update status to processing
        meeting.status = MeetingStatus.PROCESSING.value
        db.commit()
        logger.info(f"Processing meeting {meeting_id}: {file_path}")
        
        # Step 1: Get audio duration
        logger.info("Step 1: Getting audio duration...")
        duration = get_audio_duration(file_path)
        meeting.duration_seconds = int(duration)
        db.commit()
        
        # Step 2: Speech Recognition with Whisper
        logger.info("Step 2: Running speech recognition with Whisper...")
        whisper_result = transcribe_audio(file_path)
        meeting.raw_transcript = whisper_result['full_text']
        db.commit()
        
        # Step 3: Speaker Diarization
        logger.info("Step 3: Running speaker diarization with Pyannote...")
        diarized_segments = diarize_speakers(file_path)
        
        # Step 4: Merge Whisper and Pyannote results
        logger.info("Step 4: Merging transcription and diarization...")
        merged_segments = merge_transcription_and_diarization(
            whisper_result['segments'],
            diarized_segments
        )
        
        # Save transcript segments to database
        for segment in merged_segments:
            transcript = Transcript(
                meeting_id=meeting_id,
                speaker_id=segment.get('speaker_id'),
                speaker_name=segment.get('speaker_name'),
                timestamp_start=segment['start'],
                timestamp_end=segment['end'],
                text=segment['text'],
                confidence=segment.get('confidence')
            )
            db.add(transcript)
        db.commit()
        
        # Step 5: Transcript Cleaning with LLM
        logger.info("Step 5: Cleaning transcript with LLM...")
        cleaned_transcript = clean_transcript(meeting.raw_transcript)
        meeting.cleaned_transcript = cleaned_transcript
        db.commit()
        
        # Step 6: Extract participants
        logger.info("Step 6: Extracting participants...")
        participants = list(set(
            segment.get('speaker_name') or segment.get('speaker_id', '')
            for segment in merged_segments
            if segment.get('speaker_name') or segment.get('speaker_id')
        ))
        meeting.participants = participants
        
        # Mark as completed
        meeting.status = MeetingStatus.COMPLETED.value
        meeting.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"✓ Meeting {meeting_id} processing completed successfully")
    
    except Exception as e:
        logger.error(f"✗ Error processing meeting {meeting_id}: {e}")
        meeting.status = MeetingStatus.FAILED.value
        meeting.error_message = str(e)
        db.commit()
    
    finally:
        db.close()


def merge_transcription_and_diarization(whisper_segments: list, diarized_segments: list) -> list:
    """
    Merge Whisper transcription segments with Pyannote diarization
    
    Args:
        whisper_segments: List of segments from Whisper
        diarized_segments: List of speaker segments from Pyannote
        
    Returns:
        merged_segments: List of merged segments with speaker info
    """
    merged = []
    
    for whisper_seg in whisper_segments:
        seg_start = whisper_seg['start']
        seg_end = whisper_seg['end']
        
        # Find overlapping speaker in diarized segments
        speaker_info = find_speaker_for_segment(seg_start, seg_end, diarized_segments)
        
        merged.append({
            'start': seg_start,
            'end': seg_end,
            'text': whisper_seg['text'],
            'speaker_id': speaker_info.get('speaker_id'),
            'speaker_name': speaker_info.get('speaker_name'),
            'confidence': whisper_seg.get('confidence', 0.0)
        })
    
    logger.info(f"✓ Merged {len(merged)} transcript segments")
    return merged


def find_speaker_for_segment(start: float, end: float, diarized_segments: list) -> dict:
    """
    Find speaker for a given time segment
    
    Args:
        start: Start time in seconds
        end: End time in seconds
        diarized_segments: List of diarized segments
        
    Returns:
        speaker_info: Dictionary with speaker_id and speaker_name
    """
    segment_center = (start + end) / 2
    
    for seg in diarized_segments:
        if seg['start'] <= segment_center <= seg['end']:
            return {
                'speaker_id': seg.get('speaker_id'),
                'speaker_name': seg.get('speaker_name')
            }
    
    return {'speaker_id': None, 'speaker_name': None}
