"""Whisper speech recognition handler"""
import logging
import warnings
from pathlib import Path
from config.settings import settings

logger = logging.getLogger(__name__)
warnings.filterwarnings("ignore", category=FutureWarning)


def transcribe_audio(file_path: str) -> dict:
    """
    Transcribe audio using OpenAI Whisper
    
    Args:
        file_path: Path to audio/video file
        
    Returns:
        result: Dictionary with transcription results
            - full_text: Complete transcribed text
            - segments: List of segments with timestamps
            - language: Detected language
    """
    try:
        import whisper
        
        # Validate file exists
        if not Path(file_path).exists():
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        logger.info(f"Loading Whisper model: {settings.WHISPER_MODEL}")
        
        # Load Whisper model
        model = whisper.load_model(
            settings.WHISPER_MODEL,
            device=settings.WHISPER_DEVICE
        )
        logger.info(f"✓ Whisper model loaded on device: {settings.WHISPER_DEVICE}")
        
        # Transcribe audio
        logger.info(f"Transcribing audio: {file_path}")
        result = model.transcribe(
            file_path,
            language=settings.WHISPER_LANGUAGE,
            verbose=False,
            temperature=0,  # Deterministic results
            word_level_timings=True
        )
        
        # Extract full text
        full_text = result.get("text", "")
        logger.info(f"✓ Transcription complete: {len(full_text)} characters")
        logger.info(f"Detected language: {result.get('language', 'unknown')}")
        
        # Format segments
        segments = []
        for segment in result.get("segments", []):
            segments.append({
                'id': segment['id'],
                'start': segment['start'],
                'end': segment['end'],
                'text': segment['text'],
                'confidence': segment.get('confidence', 0.0)
            })
        
        return {
            'full_text': full_text,
            'segments': segments,
            'language': result.get('language', 'en'),
            'duration': result.get('duration', 0)
        }
    
    except Exception as e:
        logger.error(f"✗ Error during transcription: {e}")
        raise


def extract_audio_from_video(video_path: str, audio_path: str) -> str:
    """
    Extract audio from video file
    
    Args:
        video_path: Path to video file
        audio_path: Path to save extracted audio
        
    Returns:
        audio_path: Path to extracted audio file
    """
    try:
        from pydub import AudioSegment
        
        logger.info(f"Extracting audio from video: {video_path}")
        
        # Load video
        video = AudioSegment.from_file(video_path)
        
        # Export audio
        video.export(audio_path, format="mp3")
        logger.info(f"✓ Audio extracted: {audio_path}")
        
        return audio_path
    
    except Exception as e:
        logger.error(f"✗ Error extracting audio from video: {e}")
        raise


def format_timestamp(seconds: float) -> str:
    """
    Format seconds to HH:MM:SS format
    
    Args:
        seconds: Time in seconds
        
    Returns:
        formatted_time: Formatted time string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
