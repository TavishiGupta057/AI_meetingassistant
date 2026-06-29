"""Analytics page"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from frontend.api_client import get_api_client


def show():
    st.markdown("# 📈 Analytics")
    st.markdown("---")
    
    api_client = get_api_client()
    
    try:
        # Get all meetings
        meetings = api_client.list_meetings(skip=0, limit=100)
        
        if not meetings:
            st.info("No meetings to analyze yet.")
            return
        
        # Prepare data for charts
        df = pd.DataFrame([{
            'title': m['title'] or m['file_name'],
            'date': pd.to_datetime(m['date']),
            'duration': m['duration_seconds'] // 60,
            'status': m['status'],
            'participants': len(m.get('participants', [])),
            'sentiment': m.get('sentiment', 'unknown')
        } for m in meetings])
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Meetings", len(df))
        
        with col2:
            total_minutes = df['duration'].sum()
            st.metric("Total Minutes", int(total_minutes))
        
        with col3:
            avg_participants = df['participants'].mean()
            st.metric("Avg Participants", f"{avg_participants:.1f}")
        
        with col4:
            positive_sentiment = len(df[df['sentiment'] == 'positive'])
            st.metric("Positive Meetings", positive_sentiment)
        
        st.markdown("---")
        
        # Charts
        tab1, tab2, tab3, tab4 = st.tabs(["Trends", "Distribution", "Duration", "Participants"])
        
        with tab1:
            st.subheader("Meetings Over Time")
            df_sorted = df.sort_values('date')
            daily_meetings = df_sorted.groupby(df_sorted['date'].dt.date).size()
            
            fig = px.bar(
                x=daily_meetings.index,
                y=daily_meetings.values,
                labels={'x': 'Date', 'y': 'Number of Meetings'},
                title="Meetings Per Day"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.subheader("Status Distribution")
            
            col1, col2 = st.columns(2)
            
            with col1:
                status_counts = df['status'].value_counts()
                fig = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Status Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                sentiment_counts = df['sentiment'].value_counts()
                fig = px.pie(
                    values=sentiment_counts.values,
                    names=sentiment_counts.index,
                    title="Sentiment Distribution"
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.subheader("Meeting Duration Analysis")
            
            fig = px.histogram(
                df,
                x='duration',
                nbins=20,
                labels={'duration': 'Duration (minutes)', 'count': 'Number of Meetings'},
                title="Duration Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Average Duration", f"{df['duration'].mean():.0f} min")
            with col2:
                st.metric("Longest Meeting", f"{df['duration'].max():.0f} min")
            with col3:
                st.metric("Shortest Meeting", f"{df['duration'].min():.0f} min")
        
        with tab4:
            st.subheader("Participant Analysis")
            
            fig = px.scatter(
                df,
                x='date',
                y='participants',
                size='duration',
                color='status',
                hover_data=['title'],
                title="Participants by Meeting"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Avg Participants", f"{df['participants'].mean():.1f}")
            with col2:
                st.metric("Max Participants", f"{df['participants'].max():.0f}")
    
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")
