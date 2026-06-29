"""Main Streamlit application"""
import streamlit as st
from streamlit_option_menu import option_menu
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configure Streamlit page
st.set_page_config(
    page_title="AI Meeting Assistant",
    page_icon="📹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .subheader {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar configuration
with st.sidebar:
    st.markdown("# 🎙️ AI Meeting Assistant")
    st.markdown("---")
    
    # Navigation menu
    page = option_menu(
        "Navigation",
        ["Dashboard", "Upload Meeting", "Meeting Details", "Chat & Search", "Analytics", "Settings"],
        icons=["house", "upload", "file-earmark-text", "chat-left-dots", "bar-chart", "gear"],
        menu_icon="cast",
        default_index=0
    )

# Page routing
if page == "Dashboard":
    from pages import dashboard
    dashboard.show()

elif page == "Upload Meeting":
    from pages import upload_meeting
    upload_meeting.show()

elif page == "Meeting Details":
    from pages import meeting_details
    meeting_details.show()

elif page == "Chat & Search":
    from pages import chat_search
    chat_search.show()

elif page == "Analytics":
    from pages import analytics
    analytics.show()

elif page == "Settings":
    from pages import settings
    settings.show()
