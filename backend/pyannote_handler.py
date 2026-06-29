"""Pyannote speaker diarization handler"""
import logging
from pathlib import Path
from config.settings import settings

logger = logging.getLogger(__name__)


def diarize_speakers(file_path: str) -> list:
    """
    Identify and diarize speakers in audio using Pyannote
    
    Args:
        file_path: Path to audio/video file
        
    Returns:
        diarized_segments: List of speaker segments
            - start: Start time in seconds
            - end: End time in seconds
            - speaker_id: Speaker identifier
            - speaker_name: Speaker name (optional)
            - confidence: Confidence score
    """
    try:
        from pyannote.audio import Pipeline
        
        # Validate file exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        if not settings.PYANNOTE_HF_TOKEN:
            raise ValueError(
                "Hugging Face token not configured. "
                "Set HF_TOKEN environment variable."
            )
        
        logger.info(f"Loading Pyannote model: {settings.PYANNOTE_MODEL}")
        
        # Load pre-trained diarization pipeline
        pipeline = Pipeline.from_pretrained(
            settings.PYANNOTE_MODEL,
            use_auth_token=settings.PYANNOTE_HF_TOKEN
        )
        logger.info("✓ Pyannote pipeline loaded")
        
        # Run diarization
        logger.info(f"Running speaker diarization: {file_path}")
        diarization = pipeline(file_path)
        logger.info("✓ Speaker diarization complete")
        
        # Extract speaker segments
        segments = []
        speaker_count = 0
        speaker_names = {}  # Map speaker_id to auto-generated names
        
        for turn, _, speaker in diarization.itertracks(yield_label=True):
            if speaker not in speaker_names:
                speaker_count += 1
                speaker_names[speaker] = f"Speaker {speaker_count}"
            
            segment = {
                'start': turn.start,
                'end': turn.end,
                'speaker_id': speaker,
                'speaker_name': speaker_names[speaker],
                'confidence': 1.0  # Pyannote doesn't provide per-segment confidence
            }
            segments.append(segment)
        
        logger.info(f"✓ Identified {len(speaker_names)} unique speakers")
        logger.info(f"✓ Extracted {len(segments)} speaker segments")
        
        return segments
    
    except ImportError:
        logger.error(
            "Pyannote.audio not installed. "
            "Install with: pip install pyannote.audio"
        )
        raise
    except Exception as e:
        logger.error(f"✗ Error during speaker diarization: {e}")
        raise


def assign_speaker_names(diarized_segments: list, speaker_mapping: dict = None) -> list:
    """
    Assign custom names to speakers
    
    Args:
        diarized_segments: List of diarized segments
        speaker_mapping: Dictionary mapping speaker_id to custom names
        
    Returns:
        updated_segments: Segments with updated speaker names
    """
    if not speaker_mapping:
        return diarized_segments
    
    updated_segments = []
    for segment in diarized_segments:
        speaker_id = segment['speaker_id']
        if speaker_id in speaker_mapping:
            segment['speaker_name'] = speaker_mapping[speaker_id]
        updated_segments.append(segment)
    
    logger.info(f"✓ Assigned custom names to speakers")
    return updated_segments


def merge_adjacent_speakers(segments: list, min_gap: float = 0.5) -> list:
    """
    Merge adjacent segments from the same speaker
    
    Args:
        segments: List of speaker segments
        min_gap: Minimum gap in seconds to merge segments
        
    Returns:
        merged_segments: Merged segments
    """
    if not segments:
        return segments
    
    merged = []
    current = segments[0].copy()
    
    for segment in segments[1:]:
        # If same speaker and gap is small, merge
        if (segment['speaker_id'] == current['speaker_id'] and
            (segment['start'] - current['end']) <= min_gap):
            current['end'] = segment['end']
        else:
            merged.append(current)
            current = segment.copy()
    
    merged.append(current)
    
    logger.info(f"Merged segments from {len(segments)} to {len(merged)}")
    return merged
