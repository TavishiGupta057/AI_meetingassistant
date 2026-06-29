"""Large Language Model handler for meeting intelligence"""
import logging
import json
from typing import Dict, List, Optional
from config.settings import settings

logger = logging.getLogger(__name__)


class LLMClient:
    """Base LLM client"""
    
    def __init__(self, provider: str = settings.LLM_PROVIDER):
        self.provider = provider
        self.client = None
        self.initialize()
    
    def initialize(self):
        """Initialize LLM client based on provider"""
        if self.provider == "gemini":
            self._init_gemini()
        elif self.provider == "openai":
            self._init_openai()
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")
    
    def _init_gemini(self):
        """Initialize Google Gemini client"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.client = genai.GenerativeModel(settings.GEMINI_MODEL)
            logger.info(f"✓ Gemini client initialized: {settings.GEMINI_MODEL}")
        except Exception as e:
            logger.error(f"✗ Failed to initialize Gemini: {e}")
            raise
    
    def _init_openai(self):
        """Initialize OpenAI client"""
        try:
            import openai
            openai.api_key = settings.OPENAI_API_KEY
            self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info(f"✓ OpenAI client initialized: {settings.OPENAI_MODEL}")
        except Exception as e:
            logger.error(f"✗ Failed to initialize OpenAI: {e}")
            raise
    
    def generate(self, prompt: str, temperature: float = 0.7, max_tokens: int = 2048) -> str:
        """Generate text using LLM"""
        try:
            if self.provider == "gemini":
                response = self.client.generate_content(prompt)
                return response.text
            elif self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=settings.OPENAI_MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=temperature,
                    max_tokens=max_tokens
                )
                return response.choices[0].message.content
        except Exception as e:
            logger.error(f"✗ Error generating content: {e}")
            raise


# Global LLM client
_llm_client = None


def get_llm_client() -> LLMClient:
    """Get or create LLM client"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def clean_transcript(raw_transcript: str) -> str:
    """
    Clean and improve transcript quality
    
    Args:
        raw_transcript: Raw transcript from Whisper
        
    Returns:
        cleaned_transcript: Cleaned and improved transcript
    """
    try:
        logger.info("Cleaning transcript with LLM...")
        
        prompt = f"""You are an expert meeting transcript cleaner. Clean and improve the following meeting transcript by:
1. Removing filler words (um, uh, like, you know, etc.)
2. Correcting grammar and punctuation
3. Improving readability
4. Preserving the original meaning
5. Maintaining speaker attributions

ORIGINAL TRANSCRIPT:
{raw_transcript}

CLEANED TRANSCRIPT:
"""
        
        llm = get_llm_client()
        cleaned = llm.generate(prompt, temperature=0.3, max_tokens=len(raw_transcript) * 2)
        
        logger.info(f"✓ Transcript cleaned: {len(cleaned)} characters")
        return cleaned
    
    except Exception as e:
        logger.error(f"✗ Error cleaning transcript: {e}")
        # Return original transcript if cleaning fails
        return raw_transcript


def generate_meeting_summary(transcript: str) -> Dict[str, str]:
    """
    Generate executive and detailed summaries
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        summary: Dictionary with executive_summary and detailed_summary
    """
    try:
        logger.info("Generating meeting summaries...")
        
        prompt = f"""Analyze the following meeting transcript and provide:
1. An executive summary (2-3 sentences)
2. A detailed summary (5-7 bullet points covering key topics)

Format your response as JSON with keys "executive_summary" and "detailed_summary".

TRANSCRIPT:
{transcript}

JSON Response:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        # Parse JSON response
        result = json.loads(response)
        logger.info("✓ Summaries generated")
        return result
    
    except Exception as e:
        logger.error(f"✗ Error generating summaries: {e}")
        return {
            "executive_summary": "Unable to generate summary",
            "detailed_summary": []
        }


def extract_action_items(transcript: str) -> List[Dict]:
    """
    Extract action items from transcript
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        action_items: List of action items with task, owner, deadline, priority
    """
    try:
        logger.info("Extracting action items...")
        
        prompt = f"""Extract all action items from the following meeting transcript.
For each action item, identify:
1. Task description
2. Owner/Person responsible
3. Deadline (if mentioned)
4. Priority (low, medium, high, critical)

Return as JSON array with objects containing: task, owner, deadline, priority

TRANSCRIPT:
{transcript}

JSON Response:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        # Parse JSON response
        action_items = json.loads(response)
        logger.info(f"✓ Extracted {len(action_items)} action items")
        return action_items if isinstance(action_items, list) else []
    
    except Exception as e:
        logger.error(f"✗ Error extracting action items: {e}")
        return []


def extract_decisions(transcript: str) -> List[Dict]:
    """
    Extract key decisions from transcript
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        decisions: List of decisions with description and impact
    """
    try:
        logger.info("Extracting decisions...")
        
        prompt = f"""Extract all key decisions made in the following meeting transcript.
For each decision, provide:
1. The decision
2. Brief description of why it was decided
3. Potential impact (high, medium, low)

Return as JSON array with objects containing: decision, description, impact

TRANSCRIPT:
{transcript}

JSON Response:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        decisions = json.loads(response)
        logger.info(f"✓ Extracted {len(decisions)} decisions")
        return decisions if isinstance(decisions, list) else []
    
    except Exception as e:
        logger.error(f"✗ Error extracting decisions: {e}")
        return []


def identify_risks(transcript: str) -> List[Dict]:
    """
    Identify risks and blockers from transcript
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        risks: List of identified risks
    """
    try:
        logger.info("Identifying risks and blockers...")
        
        prompt = f"""Identify all risks, blockers, and concerns mentioned in the following meeting transcript.
For each risk, provide:
1. The risk/blocker
2. Severity (low, medium, high, critical)
3. Suggested mitigation or solution
4. Owner/Person responsible for addressing it

Return as JSON array with objects containing: risk, severity, mitigation, owner

TRANSCRIPT:
{transcript}

JSON Response:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        risks = json.loads(response)
        logger.info(f"✓ Identified {len(risks)} risks")
        return risks if isinstance(risks, list) else []
    
    except Exception as e:
        logger.error(f"✗ Error identifying risks: {e}")
        return []


def analyze_sentiment(transcript: str) -> Dict[str, float]:
    """
    Analyze overall meeting sentiment
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        sentiment: Dictionary with sentiment (positive/negative/neutral) and confidence
    """
    try:
        logger.info("Analyzing sentiment...")
        
        prompt = f"""Analyze the sentiment of the following meeting transcript.
Determine if the overall sentiment is positive, negative, or neutral.
Provide a confidence score (0-1) for your assessment.

Return as JSON with keys: sentiment, confidence, reasoning

TRANSCRIPT:
{transcript}

JSON Response:
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.3)
        
        result = json.loads(response)
        logger.info(f"✓ Sentiment analyzed: {result.get('sentiment', 'unknown')}")
        return result
    
    except Exception as e:
        logger.error(f"✗ Error analyzing sentiment: {e}")
        return {"sentiment": "unknown", "confidence": 0.0}


def extract_topics(transcript: str) -> List[str]:
    """
    Extract main topics discussed in meeting
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        topics: List of main topics
    """
    try:
        logger.info("Extracting topics...")
        
        prompt = f"""Extract the main topics discussed in the following meeting transcript.
Return as JSON array of strings with the top 5-10 topics.

TRANSCRIPT:
{transcript}

JSON Response (array of strings):
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        topics = json.loads(response)
        logger.info(f"✓ Extracted {len(topics)} topics")
        return topics if isinstance(topics, list) else []
    
    except Exception as e:
        logger.error(f"✗ Error extracting topics: {e}")
        return []


def extract_key_points(transcript: str) -> List[str]:
    """
    Extract key discussion points
    
    Args:
        transcript: Cleaned meeting transcript
        
    Returns:
        key_points: List of key discussion points
    """
    try:
        logger.info("Extracting key points...")
        
        prompt = f"""Extract the key discussion points from the following meeting transcript.
Return as JSON array of strings with bullet points covering the main points discussed.

TRANSCRIPT:
{transcript}

JSON Response (array of strings):
"""
        
        llm = get_llm_client()
        response = llm.generate(prompt, temperature=0.5)
        
        key_points = json.loads(response)
        logger.info(f"✓ Extracted {len(key_points)} key points")
        return key_points if isinstance(key_points, list) else []
    
    except Exception as e:
        logger.error(f"✗ Error extracting key points: {e}")
        return []
