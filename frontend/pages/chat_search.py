"""Chat and search page for RAG"""
import streamlit as st
from frontend.api_client import get_api_client


def show():
    st.markdown("# 🔍 Chat & Search")
    st.markdown("Ask questions about your meetings")
    st.markdown("---")
    
    api_client = get_api_client()
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    try:
        # Sidebar options
        with st.sidebar:
            st.subheader("⚙️ Search Options")
            
            # Filter by meeting
            meetings = api_client.list_meetings(skip=0, limit=50)
            meeting_options = [("All Meetings", None)]
            meeting_options.extend([(m['title'] or m['file_name'], m['id']) for m in meetings])
            
            selected_meeting_title, selected_meeting_id = st.selectbox(
                "Filter by meeting",
                options=meeting_options,
                format_func=lambda x: x[0]
            )
            
            # Top K results
            top_k = st.slider("Number of results", 1, 10, 5)
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if query := st.chat_input("Ask a question about your meetings..."):
            # Add user message to history
            st.session_state.messages.append({"role": "user", "content": query})
            
            with st.chat_message("user"):
                st.markdown(query)
            
            # Generate response
            with st.chat_message("assistant"):
                with st.spinner("Searching and generating response..."):
                    try:
                        # Call RAG chat endpoint
                        response = api_client.chat_query(
                            query=query,
                            meeting_id=selected_meeting_id,
                            top_k=top_k
                        )
                        
                        answer = response.get('answer', 'Unable to generate response')
                        sources = response.get('sources', [])
                        
                        # Display answer
                        st.markdown(answer)
                        
                        # Display sources
                        if sources:
                            with st.expander("📚 Sources"):
                                for source in sources:
                                    with st.container(border=True):
                                        st.write(f"**Similarity:** {source.get('similarity_score', 0):.0%}")
                                        if source.get('speaker_name'):
                                            st.write(f"**Speaker:** {source['speaker_name']}")
                                        if source.get('timestamp'):
                                            st.write(f"**Time:** {source['timestamp']:.0f}s")
                                        st.write(f"\n{source.get('text', '')[:200]}...")
                        
                        # Add assistant message to history
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer
                        })
                    
                    except Exception as e:
                        st.error(f"Error generating response: {str(e)}")
    
    except Exception as e:
        st.error(f"Error loading chat page: {str(e)}")
    
    # Help section
    with st.expander("💡 Example Questions"):
        st.markdown("""
        - What was discussed about the product launch?
        - Who is assigned to fix the database issue?
        - What are the pending action items?
        - Summarize the marketing discussion
        - What risks were identified?
        - When is the deployment deadline?
        """)
