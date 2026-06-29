"""Additional API endpoints for RAG chat and meeting intelligence"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from models import get_db
from models.database import Meeting, MeetingStatus
from backend.schemas import ChatQuery, ChatResponse, RetrievalResult
from backend.rag_handler import search_similar, generate_rag_response, add_to_index
from backend.llm_handler import (
    generate_meeting_summary,
    extract_action_items,
    extract_decisions,
    identify_risks,
    analyze_sentiment,
    extract_topics,
    extract_key_points
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["meeting-intelligence"])


@router.post("/process-meeting/{meeting_id}")
async def process_meeting_intelligence(
    meeting_id: int,
    db: Session = Depends(get_db)
):
    """
    Process meeting transcript through LLM intelligence pipeline
    Extracts summaries, action items, decisions, risks, sentiment, topics
    """
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        if not meeting.cleaned_transcript:
            raise HTTPException(
                status_code=400,
                detail="Cleaned transcript not available. Wait for processing to complete."
            )
        
        logger.info(f"Processing meeting intelligence for meeting {meeting_id}")
        
        transcript = meeting.cleaned_transcript
        
        # Generate summaries
        summaries = generate_meeting_summary(transcript)
        meeting.executive_summary = summaries.get('executive_summary')
        meeting.detailed_summary = summaries.get('detailed_summary')
        
        # Extract action items
        action_items_data = extract_action_items(transcript)
        for item_data in action_items_data:
            from models.database import ActionItem
            action_item = ActionItem(
                meeting_id=meeting_id,
                task=item_data.get('task'),
                owner=item_data.get('owner'),
                deadline=item_data.get('deadline'),
                priority=item_data.get('priority', 'medium')
            )
            db.add(action_item)
        
        # Extract decisions
        decisions_data = extract_decisions(transcript)
        for decision_data in decisions_data:
            from models.database import Decision
            decision = Decision(
                meeting_id=meeting_id,
                decision=decision_data.get('decision'),
                description=decision_data.get('description'),
                impact=decision_data.get('impact')
            )
            db.add(decision)
        
        # Identify risks
        risks_data = identify_risks(transcript)
        for risk_data in risks_data:
            from models.database import Risk
            risk = Risk(
                meeting_id=meeting_id,
                risk=risk_data.get('risk'),
                severity=risk_data.get('severity', 'medium'),
                mitigation=risk_data.get('mitigation'),
                owner=risk_data.get('owner')
            )
            db.add(risk)
        
        # Analyze sentiment
        sentiment_data = analyze_sentiment(transcript)
        meeting.sentiment = sentiment_data.get('sentiment')
        meeting.sentiment_confidence = sentiment_data.get('confidence')
        
        # Extract topics
        topics = extract_topics(transcript)
        meeting.topics = topics
        
        # Extract key points
        key_points = extract_key_points(transcript)
        meeting.key_points = key_points
        
        # Commit all changes
        meeting.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"✓ Meeting intelligence processing completed for meeting {meeting_id}")
        
        return {
            "message": "Meeting intelligence processed successfully",
            "meeting_id": meeting_id,
            "summaries": summaries,
            "action_items": len(action_items_data),
            "decisions": len(decisions_data),
            "risks": len(risks_data),
            "sentiment": meeting.sentiment,
            "topics": len(topics)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing meeting intelligence: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/embeddings/add-transcript/{meeting_id}")
async def add_transcript_to_embeddings(
    meeting_id: int,
    db: Session = Depends(get_db)
):
    """Add meeting transcript to embedding index for RAG"""
    try:
        meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        
        if not meeting:
            raise HTTPException(status_code=404, detail="Meeting not found")
        
        if not meeting.cleaned_transcript:
            raise HTTPException(
                status_code=400,
                detail="Cleaned transcript not available"
            )
        
        logger.info(f"Adding transcript to embeddings: meeting {meeting_id}")
        
        # Add main transcript
        from models.database import Embedding
        
        # Split transcript into chunks
        chunk_size = 500  # characters
        chunks = [
            meeting.cleaned_transcript[i:i+chunk_size]
            for i in range(0, len(meeting.cleaned_transcript), chunk_size)
        ]
        
        added_embeddings = 0
        for chunk in chunks:
            try:
                index_id = add_to_index(
                    text=chunk,
                    meeting_id=meeting_id,
                    metadata={
                        'type': 'transcript',
                        'chunk_size': len(chunk)
                    }
                )
                
                # Save to database
                embedding = Embedding(
                    meeting_id=meeting_id,
                    text_chunk=chunk,
                    embedding_vector=[],  # Would be actual embedding
                    faiss_index_id=index_id,
                    chunk_type='transcript'
                )
                db.add(embedding)
                added_embeddings += 1
            except Exception as e:
                logger.warning(f"Error adding embedding chunk: {e}")
        
        db.commit()
        logger.info(f"✓ Added {added_embeddings} embeddings for meeting {meeting_id}")
        
        return {
            "message": "Transcript added to embeddings",
            "meeting_id": meeting_id,
            "chunks_added": added_embeddings
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding to embeddings: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat", response_model=ChatResponse)
async def chat_with_rag(
    query: ChatQuery,
    db: Session = Depends(get_db)
):
    """
    Chat with RAG system to answer questions about meetings
    
    Retrieves relevant meeting segments and generates answer with sources
    """
    try:
        logger.info(f"Chat query: {query.query}")
        
        # Search similar documents
        results = search_similar(
            query=query.query,
            top_k=query.top_k,
            meeting_id=query.meeting_id
        )
        
        if not results:
            return ChatResponse(
                query=query.query,
                answer="I couldn't find relevant information about that topic in the meetings.",
                sources=[],
                confidence=0.0
            )
        
        # Convert search results to RetrievalResult objects
        sources = [
            RetrievalResult(
                text=r['text'],
                meeting_id=r['meeting_id'],
                speaker_name=r['metadata'].get('speaker_name'),
                timestamp=r['metadata'].get('timestamp'),
                similarity_score=r['similarity_score'],
                metadata=r['metadata']
            )
            for r in results
        ]
        
        # Generate response with RAG
        answer = generate_rag_response(query.query, results)
        
        # Calculate average confidence
        confidence = sum(s.similarity_score for s in sources) / len(sources) if sources else 0.0
        
        logger.info(f"✓ Generated RAG response with {len(sources)} sources")
        
        return ChatResponse(
            query=query.query,
            answer=answer,
            sources=sources,
            confidence=confidence
        )
    
    except Exception as e:
        logger.error(f"Error in chat query: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search")
async def search_meetings(
    q: str,
    top_k: int = 5,
    db: Session = Depends(get_db)
):
    """Search across all meetings"""
    try:
        results = search_similar(query=q, top_k=top_k)
        
        return {
            "query": q,
            "results_count": len(results),
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Error searching meetings: {e}")
        raise HTTPException(status_code=500, detail=str(e))
