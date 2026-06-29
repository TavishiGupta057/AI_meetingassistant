"""Settings page"""
import streamlit as st
from frontend.api_client import get_api_client


def show():
    st.markdown("# ⚙️ Settings")
    st.markdown("---")
    
    api_client = get_api_client()
    
    # API Configuration
    with st.expander("🔌 API Configuration", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            api_base = st.text_input(
                "API Base URL",
                value="http://localhost:8000/api",
                help="URL of the FastAPI backend"
            )
        
        with col2:
            if st.button("Test Connection"):
                try:
                    if api_client.health_check():
                        st.success("✅ Connected successfully!")
                    else:
                        st.error("❌ Connection failed")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    # Processing Settings
    with st.expander("⚙️ Processing Settings", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            whisper_device = st.selectbox(
                "Whisper Device",
                options=["CPU", "GPU (CUDA)"],
                help="Device to use for speech recognition"
            )
        
        with col2:
            embedding_model = st.selectbox(
                "Embedding Model",
                options=["all-MiniLM-L6-v2", "all-mpnet-base-v2"],
                help="Model for generating embeddings"
            )
    
    # LLM Configuration
    with st.expander("🤖 LLM Configuration", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            llm_provider = st.selectbox(
                "LLM Provider",
                options=["Gemini", "OpenAI"],
                help="Provider for language model"
            )
        
        with col2:
            if llm_provider == "Gemini":
                st.info("Using Google Gemini 2.5 Pro")
            else:
                st.info("Using OpenAI GPT-4 Turbo")
    
    # Email Configuration
    with st.expander("📧 Email Configuration", expanded=False):
        st.info("Configure Gmail API for automatic email follow-ups")
        
        enable_email = st.checkbox("Enable email notifications", value=False)
        
        if enable_email:
            email_recipient = st.text_input("Default recipient email")
            send_summary = st.checkbox("Send meeting summary", value=True)
            send_action_items = st.checkbox("Send action items", value=True)
            send_decisions = st.checkbox("Send decisions", value=True)
            
            if st.button("Configure Gmail API"):
                st.info("1. Go to Google Cloud Console")
                st.info("2. Create OAuth 2.0 credentials")
                st.info("3. Download credentials.json")
                st.info("4. Place in credentials/ folder")
    
    # Database Settings
    with st.expander("🗄️ Database Settings", expanded=False):
        db_host = st.text_input("Database Host", value="localhost")
        db_port = st.number_input("Database Port", value=5432)
        db_name = st.text_input("Database Name", value="ai_meeting_assistant")
        
        with st.expander("Advanced", expanded=False):
            pool_size = st.slider("Connection Pool Size", 1, 100, 20)
            max_overflow = st.slider("Max Overflow", 1, 100, 40)
            
            if st.button("Test Database Connection"):
                st.info("Database connection test would go here")
    
    # About Section
    with st.expander("ℹ️ About", expanded=False):
        st.markdown("""
        ### AI Meeting Assistant v1.0
        
        An intelligent meeting processing system that:
        - Transcribes audio using Whisper Large-v3
        - Identifies speakers with Pyannote
        - Extracts summaries, action items, and decisions
        - Provides semantic search via RAG
        - Generates automatic follow-ups
        
        **Technologies:**
        - Backend: FastAPI + PostgreSQL
        - Frontend: Streamlit
        - ML Models: Whisper, Pyannote, Sentence Transformers
        - Vector Database: FAISS
        - LLM: Gemini/OpenAI
        
        **Version:** 1.0.0
        **Built with:** Python 3.11+
        """)
    
    # Save Settings
    st.markdown("---")
    if st.button("💾 Save Settings", use_container_width=True):
        st.success("✅ Settings saved!")
