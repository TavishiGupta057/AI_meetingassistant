# AI Meeting Assistant

A comprehensive AI-powered meeting processing system that transcribes audio, identifies speakers, generates insights, and provides intelligent search capabilities.

## 🎯 Features

- **Speech Recognition**: Convert audio to text using Whisper Large-v3
- **Speaker Diarization**: Identify and track different speakers with Pyannote
- **Transcript Cleaning**: Improve transcript quality with LLM
- **Meeting Intelligence**:
  - Automatic summaries (executive & detailed)
  - Action item extraction with owners and deadlines
  - Decision tracking
  - Risk and blocker identification
  - Sentiment analysis
  - Topic extraction
  - Key discussion points
- **Semantic Search**: RAG-powered question answering about previous meetings
- **Dashboard**: Streamlit frontend with analytics and insights
- **Email Notifications**: Automatic follow-up emails with Gmail API

## 🏗️ Architecture

```
Meeting Recording
        ↓
Whisper Large-v3 (Speech Recognition)
        ↓
Pyannote (Speaker Diarization)
        ↓
LLM (Transcript Cleaning & Intelligence)
        ↓
PostgreSQL (Storage)
        ↓
Sentence Transformers + FAISS (Embeddings & Vector Search)
        ↓
RAG Chatbot (Question Answering)
        ↓
Streamlit Dashboard (Frontend)
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL (for database)
- CUDA 11.8+ (optional, for GPU acceleration)

### Installation

1. **Clone the repository**
```bash
cd ai_meeting_ass
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
# or
source venv/bin/activate  # On Linux/Mac
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
python -c "from models import init_db; init_db()"
```

### Running the Application

**Terminal 1: Start FastAPI Backend**
```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2: Start Streamlit Frontend**
```bash
cd frontend
streamlit run app.py
```

The application will be available at:
- Frontend: http://localhost:8501
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📋 Configuration

### Environment Variables (.env)

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/ai_meeting_assistant

# LLM Configuration
LLM_PROVIDER=gemini  # or "openai"
GEMINI_API_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Hugging Face (for Pyannote)
HF_TOKEN=your_huggingface_token

# Whisper
WHISPER_DEVICE=cuda  # or "cpu"

# Email
GMAIL_CREDENTIALS_FILE=credentials/gmail_credentials.json
```

### Database Setup

1. **Create PostgreSQL database**
```bash
createdb ai_meeting_assistant
```

2. **Run migrations**
```bash
python -c "from models import init_db; init_db()"
```

### LLM Setup

**For Gemini:**
1. Get API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Set `GEMINI_API_KEY` in `.env`

**For OpenAI:**
1. Get API key from [OpenAI Dashboard](https://platform.openai.com/api-keys)
2. Set `OPENAI_API_KEY` in `.env`

### Hugging Face Setup

1. Create account at [huggingface.co](https://huggingface.co)
2. Generate access token in settings
3. Set `HF_TOKEN` in `.env`

## 📁 Project Structure

```
ai_meeting_ass/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── schemas.py           # Pydantic models
│   ├── file_handler.py      # File upload handling
│   ├── audio_processor.py   # Audio processing pipeline
│   ├── whisper_handler.py   # Whisper integration
│   ├── pyannote_handler.py  # Pyannote integration
│   ├── llm_handler.py       # LLM operations
│   └── rag_handler.py       # RAG and embeddings
├── frontend/
│   ├── app.py               # Streamlit main app
│   ├── api_client.py        # API client
│   └── pages/               # Streamlit pages
│       ├── dashboard.py
│       ├── upload_meeting.py
│       ├── meeting_details.py
│       ├── chat_search.py
│       ├── analytics.py
│       └── settings.py
├── models/
│   ├── database.py          # SQLAlchemy models
│   └── __init__.py          # Database setup
├── config/
│   └── settings.py          # Configuration
├── uploads/                 # Meeting file uploads
├── data/                    # FAISS indexes and metadata
├── requirements.txt
├── .env.example
└── README.md
```

## 🔄 Processing Pipeline

### Phase 1: Upload
- User uploads MP3/WAV/MP4 file
- File validation and storage

### Phase 2: Speech Recognition
- Whisper processes audio to text
- Preserves timestamps

### Phase 3: Speaker Diarization
- Pyannote identifies speaker segments
- Assigns speaker IDs

### Phase 4: Transcript Cleaning
- LLM improves transcript quality
- Removes filler words, fixes grammar

### Phase 5: Meeting Intelligence
- Generates summaries
- Extracts action items
- Identifies decisions and risks
- Analyzes sentiment
- Extracts topics

### Phase 6: Storage & Indexing
- Saves to PostgreSQL
- Generates embeddings
- Stores in FAISS for semantic search

### Phase 7: RAG Chatbot
- User asks questions
- Semantic search retrieves relevant segments
- LLM generates answer with sources

## 🧠 AI Models Used

| Model | Purpose | Provider |
|-------|---------|----------|
| Whisper Large-v3 | Speech Recognition | OpenAI |
| Pyannote 3.1 | Speaker Diarization | Hugging Face |
| all-MiniLM-L6-v2 | Embeddings | Sentence Transformers |
| FAISS | Vector Search | Meta |
| Gemini 2.5 Pro | Language Understanding | Google |
| GPT-4 Turbo | Alternative LLM | OpenAI |

## 🛠️ Development

### Running Tests
```bash
pytest tests/
```

### API Documentation
Visit http://localhost:8000/docs for Swagger UI

### Logging
Logs are stored in the `logs/` directory

### Debugging
Enable SQL logging in settings:
```python
# In models/__init__.py
engine = create_engine(..., echo=True)
```

## 📊 Database Schema

- **meetings**: Meeting metadata and summaries
- **transcripts**: Transcript segments with speaker info
- **action_items**: Extracted tasks with owners and deadlines
- **decisions**: Meeting decisions
- **risks**: Identified risks and blockers
- **embeddings**: Vector embeddings for RAG

## 🔐 Security Considerations

- Store API keys securely using environment variables
- Use database credentials in `.env` file (not in code)
- Implement authentication for API endpoints (future)
- Validate file uploads
- Sanitize LLM inputs

## 📈 Performance Optimization

- Use CUDA for GPU acceleration (if available)
- Batch processing for embeddings
- Connection pooling for database
- FAISS index optimization
- Caching for frequently accessed data

## 🐛 Troubleshooting

### CUDA Out of Memory
- Use CPU: `WHISPER_DEVICE=cpu` in .env
- Reduce batch sizes

### Slow Speech Recognition
- Ensure CUDA is properly installed
- Use smaller Whisper model: `WHISPER_MODEL=base`

### Database Connection Errors
- Verify PostgreSQL is running
- Check DATABASE_URL in .env
- Ensure database user has permissions

### Missing Dependencies
```bash
pip install --upgrade -r requirements.txt
```

## 🚀 Future Enhancements

- [ ] Real-time meeting transcription (Zoom/Google Meet integration)
- [ ] Multi-language support improvements
- [ ] LangGraph agentic AI system
- [ ] Email follow-up automation
- [ ] Calendar integration
- [ ] Custom speaker name training
- [ ] Meeting templates
- [ ] Comparison across multiple meetings
- [ ] Export to various formats (PDF, Word, etc.)
- [ ] Web UI instead of Streamlit

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💻 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review the API documentation at /docs
- Open an issue on the repository

## 🎓 Learning Resources

- [Whisper Documentation](https://github.com/openai/whisper)
- [Pyannote Tutorial](https://github.com/pyannote/pyannote-audio)
- [FastAPI Guide](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [FAISS Guide](https://github.com/facebookresearch/faiss)
- [LangChain Docs](https://python.langchain.com/)

---

**Built with ❤️ for intelligent meeting management**
