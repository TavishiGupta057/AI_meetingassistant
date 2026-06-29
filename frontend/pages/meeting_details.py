"""Meeting details page"""
import streamlit as st
import pandas as pd
from frontend.api_client import get_api_client


def show():
    st.markdown("# 📄 Meeting Details")
    st.markdown("---")
    
    api_client = get_api_client()
    
    try:
        # Get list of meetings
        meetings = api_client.list_meetings(skip=0, limit=50)
        
        if not meetings:
            st.info("No meetings available. Upload one first.")
            return
        
        # Select meeting
        meeting_options = {m['title'] or m['file_name']: m['id'] for m in meetings}
        selected_title = st.selectbox(
            "Select a meeting",
            options=list(meeting_options.keys())
        )
        
        meeting_id = meeting_options[selected_title]
        
        # Get detailed meeting info
        meeting = api_client.get_meeting(meeting_id)
        
        # Display meeting info
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Status", meeting['status'].upper())
        with col2:
            st.metric("Duration", f"{meeting['duration_seconds'] // 60} min")
        with col3:
            st.metric("Date", pd.to_datetime(meeting['date']).strftime("%Y-%m-%d"))
        with col4:
            st.metric("Participants", len(meeting.get('participants', [])))
        
        st.markdown("---")
        
        # Tabs for different sections
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
            "Summary", "Transcript", "Action Items", "Decisions", "Risks", "Analysis"
        ])
        
        with tab1:
            st.subheader("Meeting Summary")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("**Executive Summary**")
                if meeting.get('executive_summary'):
                    st.write(meeting['executive_summary'])
                else:
                    st.info("Summary not available yet.")
            
            with col2:
                st.markdown("**Participants**")
                if meeting.get('participants'):
                    for participant in meeting['participants']:
                        st.write(f"• {participant}")
                else:
                    st.info("Participant info not available.")
        
        with tab2:
            st.subheader("Transcript")
            
            if meeting.get('cleaned_transcript'):
                st.text_area(
                    "Cleaned Transcript",
                    value=meeting['cleaned_transcript'],
                    height=400,
                    disabled=True
                )
            else:
                st.info("Transcript not available yet.")
            
            # Detailed transcripts
            if meeting.get('transcripts'):
                st.markdown("**Detailed Speaker Segments**")
                
                transcript_data = []
                for seg in meeting['transcripts']:
                    transcript_data.append({
                        'Speaker': seg.get('speaker_name') or seg.get('speaker_id', 'Unknown'),
                        'Time': f"{seg['timestamp_start']:.0f}s - {seg['timestamp_end']:.0f}s",
                        'Text': seg['text']
                    })
                
                df = pd.DataFrame(transcript_data)
                st.dataframe(df, use_container_width=True, height=300)
        
        with tab3:
            st.subheader("Action Items")
            
            if meeting.get('action_items'):
                for idx, item in enumerate(meeting['action_items'], 1):
                    with st.expander(f"📋 {item['task'][:50]}..."):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Owner:** {item.get('owner', 'Unassigned')}")
                            st.write(f"**Priority:** {item.get('priority', 'Medium').upper()}")
                        
                        with col2:
                            st.write(f"**Status:** {item.get('status', 'Pending').upper()}")
                            if item.get('deadline'):
                                st.write(f"**Deadline:** {item['deadline']}")
                        
                        st.write(f"\n{item['task']}")
            else:
                st.info("No action items found.")
        
        with tab4:
            st.subheader("Decisions")
            
            if meeting.get('decisions'):
                for idx, decision in enumerate(meeting['decisions'], 1):
                    with st.expander(f"✅ {decision['decision'][:50]}..."):
                        st.write(decision['decision'])
                        
                        if decision.get('description'):
                            st.markdown("**Details:**")
                            st.write(decision['description'])
                        
                        if decision.get('impact'):
                            st.markdown(f"**Impact:** {decision['impact'].upper()}")
            else:
                st.info("No decisions found.")
        
        with tab5:
            st.subheader("Risks & Blockers")
            
            if meeting.get('risks'):
                for idx, risk in enumerate(meeting['risks'], 1):
                    with st.expander(f"⚠️ {risk['risk'][:50]}..."):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write(f"**Severity:** {risk.get('severity', 'Medium').upper()}")
                            st.write(f"**Owner:** {risk.get('owner', 'Unassigned')}")
                        
                        with col2:
                            if risk.get('mitigation'):
                                st.markdown("**Mitigation:**")
                                st.write(risk['mitigation'])
            else:
                st.info("No risks identified.")
        
        with tab6:
            st.subheader("Meeting Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Sentiment**")
                if meeting.get('sentiment'):
                    sentiment = meeting['sentiment'].upper()
                    confidence = meeting.get('sentiment_confidence', 0)
                    
                    emoji = "😊" if sentiment == "POSITIVE" else "😞" if sentiment == "NEGATIVE" else "😐"
                    st.write(f"{emoji} {sentiment} (Confidence: {confidence:.0%})")
                else:
                    st.info("Sentiment not available.")
            
            with col2:
                st.markdown("**Topics**")
                if meeting.get('topics'):
                    for topic in meeting['topics']:
                        st.write(f"• {topic}")
                else:
                    st.info("Topics not available.")
            
            st.markdown("**Key Discussion Points**")
            if meeting.get('key_points'):
                for point in meeting['key_points']:
                    st.write(f"• {point}")
            else:
                st.info("Key points not available.")
    
    except Exception as e:
        st.error(f"Error loading meeting details: {str(e)}")
