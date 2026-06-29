"""API client for Streamlit frontend"""
import requests
import streamlit as st
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

API_BASE_URL = "http://localhost:8000/api"


class APIClient:
    """API client for communicating with FastAPI backend"""
    
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
    
    def upload_meeting(self, file, title: Optional[str] = None) -> Dict:
        """Upload a meeting file"""
        try:
            files = {"file": file}
            data = {"title": title} if title else {}
            
            response = requests.post(
                f"{self.base_url}/meetings/upload",
                files=files,
                data=data,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error uploading meeting: {e}")
            raise
    
    def get_meeting(self, meeting_id: int) -> Dict:
        """Get meeting details"""
        try:
            response = requests.get(
                f"{self.base_url}/meetings/{meeting_id}",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error getting meeting: {e}")
            raise
    
    def list_meetings(self, skip: int = 0, limit: int = 10, status: Optional[str] = None) -> List[Dict]:
        """List meetings"""
        try:
            params = {"skip": skip, "limit": limit}
            if status:
                params["status"] = status
            
            response = requests.get(
                f"{self.base_url}/meetings",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error listing meetings: {e}")
            raise
    
    def delete_meeting(self, meeting_id: int) -> Dict:
        """Delete a meeting"""
        try:
            response = requests.delete(
                f"{self.base_url}/meetings/{meeting_id}",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error deleting meeting: {e}")
            raise
    
    def chat_query(self, query: str, meeting_id: Optional[int] = None, top_k: int = 5) -> Dict:
        """Send chat query to RAG chatbot"""
        try:
            payload = {
                "query": query,
                "top_k": top_k
            }
            if meeting_id:
                payload["meeting_id"] = meeting_id
            
            response = requests.post(
                f"{self.base_url}/chat",
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error sending chat query: {e}")
            raise
    
    def health_check(self) -> bool:
        """Check API health"""
        try:
            response = requests.get(
                f"{self.base_url.replace('/api', '')}/health",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"API health check failed: {e}")
            return False


@st.cache_resource
def get_api_client() -> APIClient:
    """Get cached API client instance"""
    return APIClient()
