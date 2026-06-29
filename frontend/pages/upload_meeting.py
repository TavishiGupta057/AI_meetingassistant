"""Upload meeting page"""
import streamlit as st
from frontend.api_client import get_api_client
from config.settings import settings


def show():
    st.markdown("# 📤 Upload Meeting")
    st.markdown("---")
    
    api_client = get_api_client()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Upload Meeting Recording")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Select a meeting recording",
            type=settings.ALLOWED_AUDIO_FORMATS + settings.ALLOWED_VIDEO_FORMATS,
            help=f"Supported formats: {', '.join(settings.ALLOWED_AUDIO_FORMATS + settings.ALLOWED_VIDEO_FORMATS)}"
        )
        
        if uploaded_file:
            st.write(f"**File:** {uploaded_file.name}")
            st.write(f"**Size:** {uploaded_file.size / (1024*1024):.2f} MB")
            
            # Optional title input
            title = st.text_input(
                "Meeting Title (optional)",
                value=uploaded_file.name.rsplit('.', 1)[0],
                help="Give this meeting a descriptive title"
            )
            
            # Participants (optional)
            participants_input = st.text_area(
                "Participants (optional)",
                placeholder="Enter participant names, separated by commas",
                help="e.g., John Doe, Sarah Smith, Mike Johnson"
            )
            
            # Upload button
            if st.button("🚀 Upload & Process", use_container_width=True):
                try:
                    with st.spinner("Uploading meeting..."):
                        # Parse participants
                        participants = [p.strip() for p in participants_input.split(',') if p.strip()]
                        
                        # Upload file
                        result = api_client.upload_meeting(uploaded_file, title)
                        
                        st.success(f"✅ Meeting uploaded successfully!")
                        st.info(f"**Meeting ID:** {result['id']}")
                        st.info("Processing has started. It may take a few minutes depending on the recording length.")
                        
                        # Show processing info
                        with st.expander("Processing Details"):
                            st.json({
                                'Meeting ID': result['id'],
                                'Title': result['title'],
                                'Status': result['status'],
                                'File': result['file_name'],
                                'File Size': f"{result['file_size_mb']:.2f} MB"
                            })
                
                except Exception as e:
                    st.error(f"Error uploading meeting: {str(e)}")
    
    with col2:
        st.subheader("ℹ️ Supported Formats")
        
        st.markdown("**Audio Formats:**")
        for fmt in settings.ALLOWED_AUDIO_FORMATS:
            st.write(f"• {fmt.upper()}")
        
        st.markdown("**Video Formats:**")
        for fmt in settings.ALLOWED_VIDEO_FORMATS:
            st.write(f"• {fmt.upper()}")
        
        st.markdown("---")
        st.markdown(f"**Max File Size:** {settings.MAX_FILE_SIZE_MB} MB")
        
        st.markdown("---")
        st.subheader("📋 What Happens Next?")
        st.markdown("""
        1. **Speech Recognition** - Convert audio to text
        2. **Speaker Diarization** - Identify speakers
        3. **Transcript Cleaning** - Improve quality
        4. **Intelligence** - Extract summaries, action items, decisions, risks
        5. **Storage** - Save to database
        6. **Indexing** - Create embeddings for search
        """)
