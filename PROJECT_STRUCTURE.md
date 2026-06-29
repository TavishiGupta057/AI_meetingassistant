# 📖 Project Structure & Architecture Explained

## 🗂️ Directory Structure

```
ai_meeting_ass/
│
├── backend/                          # FastAPI Backend
│   ├── __init__.py
│   ├── main.py                       # FastAPI app, routes, startup
│   ├── schemas.py                    # Pydantic request/response models
│   ├── file_handler.py               # File upload validation & storage
│   ├── audio_processor.py            # Main processing pipeline orchestrator
│   ├── whisper_handler.py            # OpenAI Whisper integration
│   ├── pyannote_handler.py           # Pyannote speaker diarization
│   ├── llm_handler.py                # LLM operations (summary, extraction)
│   ├── rag_handler.py                # Embeddings, FAISS, RAG
│   ├── email_handler.py              # Gmail API integration
│   └── intelligence_routes.py        # Additional intelligence endpoints
│
├── frontend/                         # Streamlit Frontend
│   ├── __init__.py
│   ├── app.py                        # Main Streamlit app
│   ├── api_client.py                 # API client for backend communication
│   └── pages/                        # Streamlit pages
│       ├── __init__.py
│       ├── dashboard.py              # Meeting overview & metrics
│       ├── upload_meeting.py         # File upload interface
│       ├── meeting_details.py        # View full meeting details
│       ├── chat_search.py            # RAG chatbot interface
│       ├── analytics.py              # Analytics & statistics
│       └── settings.py               # Application settings
│
├── models/                           # Database Models & Setup
│   ├── __init__.py                   # DB session management
│   └── database.py                   # SQLAlchemy models (Meeting, Transcript, ActionItem, etc.)
│
├── config/                           # Configuration
│   ├── __init__.py
│   └── settings.py                   # Settings management with Pydantic
│
├── uploads/                          # Meeting file uploads (created automatically)
│   └── [audio/video files]
│
├── data/                             # FAISS indexes and metadata
│   ├── faiss_index.bin
│   └── faiss_metadata.pkl
│
├── logs/                             # Application logs
│   └── app.log
│
├── credentials/                      # API credentials (Gmail, etc.)
│   ├── gmail_credentials.json
│   └── token.json
│
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment template
├── .env                              # Local environment (create from example)
├── setup.py                          # Automated setup script
├── Dockerfile                        # Docker image definition
├── docker-compose.yml                # Docker Compose orchestration
├── README.md                         # Full documentation
├── QUICKSTART.md                     # Quick start guide
├── IMPLEMENTATION_GUIDE.md           # Implementation steps
└── PROJECT_STRUCTURE.md              # This file
```

## 🔧 Core Components

### 1. Backend (FastAPI)

**Main Application**: `backend/main.py`
- Starts FastAPI server on port 8000
- Handles file uploads
- Manages database connections
- Orchestrates background processing tasks

**Key Endpoints**:
- `POST /api/meetings/upload` - Upload audio/video
- `GET /api/meetings/{id}` - Get meeting details
- `GET /api/meetings` - List all meetings
- `POST /api/chat` - RAG chatbot
- `GET /health` - Health check

### 2. Frontend (Streamlit)

**Main Application**: `frontend/app.py`
- Multi-page Streamlit interface
- Navigation menu with 6 main sections
- Real-time status updates

**Pages**:
1. **Dashboard** - Overview of all meetings
2. **Upload Meeting** - File upload interface
3. **Meeting Details** - Full meeting information
4. **Chat & Search** - RAG chatbot
5. **Analytics** - Statistics and trends
6. **Settings** - Configuration

### 3. Database (PostgreSQL + SQLAlchemy)

**Models** (`models/database.py`):

```
Meeting (base entity)
├── Transcript (speech segments with speakers)
├── ActionItem (tasks with owners & deadlines)
├── Decision (meeting decisions)
├── Risk (identified risks/blockers)
└── Embedding (vector embeddings for RAG)
```

**Schema**:
- `meetings` - Metadata, summaries, status
- `transcripts` - Speaker segments with timestamps
- `action_items` - Tasks with owners, deadlines, priority
- `decisions` - Meeting decisions and impact
- `risks` - Identified risks with severity
- `embeddings` - Vector embeddings for semantic search

### 4. Audio Processing Pipeline

**File**: `backend/audio_processor.py`

**Sequence**:
```
1. Validate file
2. Get audio duration
3. Speech Recognition (Whisper)
   - Convert audio → text
   - Preserve timestamps
4. Speaker Diarization (Pyannote)
   - Identify speakers
   - Segment by speaker
5. Merge results
6. Store transcripts in DB
7. Clean transcript (LLM)
8. Generate embeddings
9. Update Meeting status
```

### 5. AI Models

**Speech Recognition**: `backend/whisper_handler.py`
- Model: Whisper Large-v3
- Input: Audio file
- Output: Text with timestamps
- Features: Multilingual, noisy audio handling

**Speaker Diarization**: `backend/pyannote_handler.py`
- Model: Pyannote 3.1
- Input: Audio file
- Output: Speaker segments with IDs
- Features: Automatic speaker detection

**LLM Operations**: `backend/llm_handler.py`
- Models: Gemini 2.5 Pro or GPT-4 Turbo
- Tasks:
  - Transcript cleaning
  - Summary generation
  - Action item extraction
  - Decision tracking
  - Risk identification
  - Sentiment analysis
  - Topic extraction

**Embeddings & Search**: `backend/rag_handler.py`
- Model: all-MiniLM-L6-v2 (384-dim embeddings)
- Vector DB: FAISS
- Purpose: Semantic search for RAG

### 6. Email Integration

**File**: `backend/email_handler.py`
- API: Gmail API v1
- Features:
  - Send meeting summaries
  - Include action items
  - Include decisions
  - HTML formatting

## 📊 Data Flow

### Meeting Upload Flow
```
User → Upload File → Validation → Save to Disk → 
Create Meeting Record → Background Task Queue → 
Process Audio → Update DB → User Sees Results
```

### Intelligence Processing Flow
```
Raw Transcript → LLM Processing →
├─ Executive Summary
├─ Detailed Summary
├─ Action Items (Owner, Deadline, Priority)
├─ Decisions (Impact)
├─ Risks (Severity, Mitigation)
├─ Sentiment Analysis
├─ Topic Extraction
└─ Key Points
→ Store in DB
```

### RAG Search Flow
```
User Query → Embed Query → FAISS Search → 
Retrieve Top-K Results → Prompt LLM with Context → 
Generate Answer → Return with Sources
```

## 🔐 Configuration Management

**File**: `config/settings.py`

Settings handled through:
- Environment variables (`.env`)
- Pydantic settings model
- Type-safe configuration
- Runtime validation

**Key Settings**:
- Database connection URL
- API keys (Gemini, OpenAI, Hugging Face)
- Model names and sizes
- Device selection (CUDA/CPU)
- File upload limits
- RAG parameters

## 🗃️ Database Schema

### Meetings Table
```sql
meetings (
  id INTEGER PRIMARY KEY,
  title VARCHAR(255),
  date DATETIME,
  duration_seconds INTEGER,
  participants JSON,
  status VARCHAR(20),           -- pending, processing, completed, failed
  raw_transcript TEXT,
  cleaned_transcript TEXT,
  executive_summary TEXT,
  detailed_summary TEXT,
  sentiment VARCHAR(50),
  sentiment_confidence FLOAT,
  topics JSON,
  key_points JSON,
  created_at DATETIME,
  updated_at DATETIME
)
```

### Transcripts Table
```sql
transcripts (
  id INTEGER PRIMARY KEY,
  meeting_id INTEGER FOREIGN KEY,
  speaker_id VARCHAR(50),
  speaker_name VARCHAR(255),
  timestamp_start FLOAT,
  timestamp_end FLOAT,
  text TEXT,
  cleaned_text TEXT,
  confidence FLOAT
)
```

### Action Items Table
```sql
action_items (
  id INTEGER PRIMARY KEY,
  meeting_id INTEGER FOREIGN KEY,
  task TEXT,
  owner VARCHAR(255),
  deadline DATETIME,
  priority VARCHAR(20),         -- low, medium, high, critical
  status VARCHAR(20),           -- pending, in_progress, completed
  description TEXT
)
```

## 🚀 Deployment Options

### Local Development
```bash
python setup.py
# Edit .env
cd backend && python -m uvicorn main:app --reload
cd frontend && streamlit run app.py
```

### Docker Deployment
```bash
docker-compose up
```

### Production (Future)
- Use uvicorn with gunicorn
- Set up Nginx reverse proxy
- Use managed PostgreSQL
- Separate FAISS index management

## 🔄 Processing Performance

**Typical Processing Times** (per meeting):
- File Upload: < 1 second
- Whisper (5 min audio): 2-3 minutes
- Pyannote: 30 seconds - 1 minute
- LLM Processing: 30 seconds - 1 minute
- Embedding Generation: 10-20 seconds
- **Total**: 3-5 minutes (with GPU)

**Optimization**:
- GPU acceleration (CUDA)
- Batch processing
- Connection pooling
- Index optimization

## 📈 Scalability Considerations

**Current Architecture**:
- Single-server deployment
- In-memory model loading
- Local FAISS index

**For Scaling**:
1. Use message queue (Celery, RabbitMQ)
2. Use managed vector DB (Pinecone, Weaviate)
3. Horizontal scaling of API servers
4. Database replication
5. Model serving (vLLM, TorchServe)

## 🔌 API Endpoints Summary

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/api/meetings/upload` | Upload meeting file |
| GET | `/api/meetings` | List all meetings |
| GET | `/api/meetings/{id}` | Get meeting details |
| DELETE | `/api/meetings/{id}` | Delete meeting |
| POST | `/api/process-meeting/{id}` | Process intelligence |
| POST | `/api/embeddings/add-transcript/{id}` | Add to search index |
| POST | `/api/chat` | RAG chat query |
| GET | `/api/search` | Search meetings |
| GET | `/health` | Health check |

## 🧪 Testing Strategy

**Unit Tests**:
- Model validation (Pydantic)
- File validation
- LLM prompt generation
- Embedding similarity

**Integration Tests**:
- Database operations
- API endpoints
- Audio processing pipeline
- RAG retrieval

**End-to-End Tests**:
- Full meeting upload & processing
- Chat query with results
- Multi-meeting search

## 📚 File Dependencies

```
main.py depends on:
├── schemas.py (API models)
├── file_handler.py (upload logic)
├── audio_processor.py (processing pipeline)
├── intelligence_routes.py (additional routes)
└── models/__init__.py (DB setup)

audio_processor.py depends on:
├── whisper_handler.py
├── pyannote_handler.py
├── llm_handler.py
└── models/database.py

rag_handler.py depends on:
├── llm_handler.py
├── sentence_transformers
└── faiss

frontend/app.py depends on:
├── api_client.py
└── pages/*.py

api_client.py depends on:
└── requests library
```

## 🎯 Implementation Phases

**Phase 0 (DONE)**: Infrastructure & Setup
- Project structure
- Database schema
- API framework
- Frontend framework

**Phase 1-4**: Audio Processing
- File upload
- Speech recognition
- Speaker identification
- Transcript cleaning

**Phase 5-8**: Intelligence & Storage
- LLM processing
- Database storage
- Embeddings
- Vector search

**Phase 9-11**: User Features
- RAG chatbot
- Dashboard
- Analytics
- Notifications

---

**For detailed implementation, see [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md)**
