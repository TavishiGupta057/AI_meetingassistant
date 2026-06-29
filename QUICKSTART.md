# ⚡ Quick Start Guide

Get AI Meeting Assistant running in 5 minutes!

## Prerequisites
- Python 3.11+
- PostgreSQL (local or remote)
- API keys for Gemini or OpenAI

## 🚀 Installation (Windows/Mac/Linux)

### Step 1: Clone and Setup
```bash
cd ai_meeting_ass
python setup.py
```

This will:
- ✅ Check Python version
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Create necessary directories
- ✅ Setup .env file

### Step 2: Configure API Keys

Edit `.env` file with your API keys:

**Option A: Using Google Gemini**
```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_from_aistudio.google.com
```

**Option B: Using OpenAI**
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_from_platform.openai.com
```

**Hugging Face (for speaker diarization)**
```env
HF_TOKEN=your_token_from_huggingface.co
```

### Step 3: Database Setup

**Using Local PostgreSQL:**

```bash
# Windows (if PostgreSQL is installed)
psql -U postgres -c "CREATE DATABASE ai_meeting_assistant;"

# Mac/Linux
createdb ai_meeting_assistant
```

Update `.env`:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_meeting_assistant
```

### Step 4: Start the Application

**Terminal 1 - Backend API:**
```bash
# Windows
venv\Scripts\activate
cd backend
python -m uvicorn main:app --reload

# Mac/Linux
source venv/bin/activate
cd backend
python -m uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
# Windows
venv\Scripts\activate
cd frontend
streamlit run app.py

# Mac/Linux
source venv/bin/activate
cd frontend
streamlit run app.py
```

### Step 5: Access the Application

- **Frontend**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs

## 📋 First Steps

1. **Upload a Meeting**
   - Go to "Upload Meeting" page
   - Select an audio/video file (MP3, WAV, MP4)
   - Wait for processing (2-5 minutes depending on file size)

2. **View Results**
   - Go to "Meeting Details"
   - Select your meeting
   - See transcript, summary, action items, decisions, risks

3. **Search Meetings**
   - Go to "Chat & Search"
   - Ask questions about your meetings
   - Get answers with sources

4. **View Analytics**
   - Go to "Analytics"
   - See meeting trends and statistics

## 🐳 Using Docker (Optional)

```bash
# Copy example environment
cp .env.example .env

# Edit .env with your API keys

# Start with Docker Compose
docker-compose up

# Access at:
# Frontend: http://localhost:8501
# API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## 🛠️ Troubleshooting

### "ModuleNotFoundError: No module named 'X'"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### "Connection refused to PostgreSQL"
```bash
# Check if PostgreSQL is running
# Windows: Services -> PostgreSQL
# Mac: brew services start postgresql
# Linux: sudo service postgresql start
```

### "CUDA out of memory"
```env
WHISPER_DEVICE=cpu
```

### "API returns 503"
- Check PostgreSQL is running
- Check DATABASE_URL in .env is correct
- Run: `python -c "from models import init_db; init_db()"`

## 📁 Supported File Formats

**Audio**: MP3, WAV, M4A, FLAC
**Video**: MP4, AVI, MOV
**Max Size**: 500MB

## 🎯 What Happens After Upload

1. **Speech Recognition** (~1-2 min)
   - Whisper converts audio to text

2. **Speaker Diarization** (~30 sec - 1 min)
   - Pyannote identifies speakers

3. **Transcript Cleaning** (~10-20 sec)
   - LLM improves transcript quality

4. **Meeting Intelligence** (~30 sec - 1 min)
   - Generates summaries
   - Extracts action items
   - Identifies decisions
   - Detects risks
   - Analyzes sentiment

5. **Indexing** (~10-20 sec)
   - Creates embeddings for search

**Total time**: 2-5 minutes depending on file size and device

## 📚 API Examples

### Upload a Meeting
```bash
curl -X POST "http://localhost:8000/api/meetings/upload" \
  -F "file=@recording.mp3" \
  -F "title=Q4 Planning"
```

### Get Meeting Details
```bash
curl "http://localhost:8000/api/meetings/1"
```

### Chat with RAG
```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What were the action items?",
    "top_k": 5
  }'
```

## 🔑 API Keys Required

| Service | Where to Get | What For |
|---------|-------------|----------|
| Gemini | aistudio.google.com | LLM (free tier available) |
| OpenAI | platform.openai.com | Alternative LLM |
| Hugging Face | huggingface.co | Speaker diarization |

## 📖 Full Documentation

See [README.md](README.md) for:
- Detailed setup instructions
- Configuration options
- API documentation
- Deployment guide
- Troubleshooting

## 🆘 Need Help?

1. Check the troubleshooting section above
2. Review API docs at http://localhost:8000/docs
3. Check logs in `logs/` directory
4. Read the full README.md

## ✨ Pro Tips

- Use GPU for faster processing: `WHISPER_DEVICE=cuda`
- Process meetings during off-hours for long recordings
- Export meeting summaries as email reports
- Search across multiple meetings with RAG

## 🎓 Learning Resources

- [Whisper](https://github.com/openai/whisper)
- [Pyannote](https://github.com/pyannote/pyannote-audio)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://docs.streamlit.io/)

---

**Ready to use AI for smarter meetings? Let's go! 🚀**
