"""Dashboard page"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from frontend.api_client import get_api_client


def show():
    st.markdown("# 📊 Dashboard")
    st.markdown("---")
    
    api_client = get_api_client()
    
    try:
        # Check API health
        if not api_client.health_check():
            st.error("⚠️ API is not responding. Please ensure the backend is running.")
            return
        
        # Get recent meetings
        meetings = api_client.list_meetings(skip=0, limit=10)
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Meetings", len(meetings))
        
        with col2:
            completed = len([m for m in meetings if m['status'] == 'completed'])
            st.metric("Completed", completed)
        
        with col3:
            pending = len([m for m in meetings if m['status'] == 'pending'])
            st.metric("Processing", pending)
        
        with col4:
            total_duration = sum(int(m['duration_seconds']) for m in meetings if m['duration_seconds'])
            hours = total_duration // 3600
            st.metric("Total Hours", hours)
        
        st.markdown("---")
        
        # Recent meetings table
        st.subheader("Recent Meetings")
        
        if meetings:
            df_data = []
            for m in meetings:
                df_data.append({
                    'Title': m.get('title', m['file_name']),
                    'Date': pd.to_datetime(m['date']).strftime("%Y-%m-%d %H:%M"),
                    'Duration': f"{int(m['duration_seconds']) // 60} min",
                    'Status': m['status'].capitalize(),
                    'Participants': ', '.join(m.get('participants', [])[:3]) if m.get('participants') else 'N/A'
                })
            
            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No meetings uploaded yet. Upload one to get started!")
    
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")
