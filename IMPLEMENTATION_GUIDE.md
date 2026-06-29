# 🚀 Implementation Guide - Next Steps

## Current Status: Phase 0 Complete ✅

You now have:
- ✅ Complete project structure
- ✅ Database models and schema
- ✅ FastAPI backend framework
- ✅ Streamlit frontend with all pages
- ✅ Configuration management
- ✅ Docker setup
- ✅ All handler code ready to integrate

## Phase 2-3: Audio Processing Implementation

The next critical phases are implementing the actual audio processing pipeline. Here's what to do:

### Step 1: Verify Environment & Dependencies

```bash
# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Check Python version
python --version  # Should be 3.11+

# Install dependencies
pip install -r requirements.txt

# Test imports
python -c "import whisper, pyannote, fastapi, streamlit; print('✓ All imports successful')"
```

### Step 2: Set Up API Keys

Edit `.env` file:

```env
# LLM Configuration (choose one)
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
# OR
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key_here

# Hugging Face Token (REQUIRED for Pyannote)
HF_TOKEN=your_hf_token_here

# Whisper
WHISPER_DEVICE=cuda  # or cpu if no GPU

# Database (update if needed)
DATABASE_URL=postgresql://user:password@localhost:5432/ai_meeting_assistant
```

### Step 3: Test Audio Processing Models

```python
# test_models.py
import logging
from backend.whisper_handler import transcribe_audio
from backend.pyannote_handler import diarize_speakers

logging.basicConfig(level=logging.INFO)

# Test with a sample audio file
audio_file = "sample_audio.mp3"  # Use a short test file

# Test Whisper
print("Testing Whisper...")
result = transcribe_audio(audio_file)
print(f"✓ Transcription: {result['full_text'][:100]}...")

# Test Pyannote
print("\nTesting Pyannote...")
speakers = diarize_speakers(audio_file)
print(f"✓ Found {len(speakers)} speaker segments")
```

Run it:
```bash
python test_models.py
```

### Step 4: Test Database Connection

```bash
# Initialize database tables
python -c "from models import init_db; init_db()"

# Test connection
python -c "
from models import SessionLocal
db = SessionLocal()
db.execute('SELECT 1')
print('✓ Database connected')
"
```

### Step 5: Start Backend

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- http://localhost:8000
- Swagger UI: http://localhost:8000/docs

### Step 6: Start Frontend

In a new terminal:
```bash
cd frontend
streamlit run app.py
```

Access at: http://localhost:8501

### Step 7: Test Upload Pipeline

1. Open Streamlit at http://localhost:8501
2. Go to "Upload Meeting"
3. Upload a test audio file (MP3 or WAV, 1-5 minutes)
4. Monitor backend logs for processing
5. Check "Meeting Details" to see results

## Troubleshooting Common Issues

### Issue: "ModuleNotFoundError: No module named 'whisper'"
**Solution**: Reinstall requirements
```bash
pip install --upgrade -r requirements.txt
```

### Issue: "CUDA out of memory"
**Solution**: Use CPU instead
```env
WHISPER_DEVICE=cpu
```

### Issue: "ImportError: cannot import name 'Pipeline' from pyannote.audio"
**Solution**: Install correct version
```bash
pip install pyannote.audio==3.0.1
```

### Issue: "Pyannote requires HF_TOKEN"
**Solution**: Get token from https://huggingface.co/settings/tokens
```env
HF_TOKEN=your_token_here
```

### Issue: "Database connection refused"
**Solution**: 
1. Make sure PostgreSQL is running
2. Check connection string in .env
3. Create database: `createdb ai_meeting_assistant`

## Testing Checklist

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed successfully
- [ ] .env file configured with API keys
- [ ] PostgreSQL running
- [ ] Database tables created
- [ ] Whisper model loads without errors
- [ ] Pyannote model loads with HF_TOKEN
- [ ] FastAPI starts on port 8000
- [ ] Streamlit starts on port 8501
- [ ] File upload page works
- [ ] Sample audio file processes successfully
- [ ] Results appear in Meeting Details

## Performance Tips

### For Faster Processing:
1. **Use GPU**: `WHISPER_DEVICE=cuda` (requires NVIDIA GPU + CUDA)
2. **Use Smaller Whisper Model** (optional):
   ```python
   # In config/settings.py
   WHISPER_MODEL = "base"  # Faster but less accurate
   ```

### For Production:
1. Set `WHISPER_DEVICE=cuda` for GPU acceleration
2. Increase database connection pool in settings
3. Use larger FAISS batch sizes
4. Run in Docker container

## Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                Streamlit Frontend                    │
│  (Upload, Dashboard, Details, Chat, Analytics)      │
└───────────────────┬─────────────────────────────────┘
                    │
                    │ HTTP/JSON
                    ▼
┌─────────────────────────────────────────────────────┐
│              FastAPI Backend                         │
│  • File Upload & Validation                          │
│  • Audio Processing Pipeline                         │
│  • Meeting Intelligence                              │
│  • RAG Chatbot                                        │
└───────────┬─────────────────┬───────────────────────┘
            │                 │
            ▼                 ▼
    ┌──────────────┐  ┌─────────────────┐
    │ PostgreSQL   │  │ FAISS Index     │
    │ Database     │  │ + Embeddings    │
    └──────────────┘  └─────────────────┘
            │                 │
            └────────┬────────┘
                     ▼
        ┌────────────────────────────┐
        │   AI Models                │
        │ • Whisper (Speech)         │
        │ • Pyannote (Speakers)      │
        │ • Gemini/OpenAI (LLM)      │
        │ • Sentence Transformers    │
        └────────────────────────────┘
```

## File Upload Flow Diagram

```
User uploads file
        │
        ▼
FastAPI /meetings/upload
        │
        ▼
Validate file (extension, size)
        │
        ▼
Save to disk (uploads/ folder)
        │
        ▼
Create Meeting record in DB
        │
        ▼
Queue background task
        │
        ▼
process_meeting_audio() [Background]
        │
        ├─→ Get audio duration
        │
        ├─→ Whisper: Speech to Text
        │
        ├─→ Pyannote: Speaker Diarization
        │
        ├─→ Merge results
        │
        ├─→ Save transcript segments
        │
        ├─→ LLM: Clean transcript
        │
        ├─→ Generate embeddings
        │
        └─→ Update Meeting status: COMPLETED
                │
                ▼
        User sees results in UI
```

## Next Detailed Steps

### Immediate (Today):
1. Run setup.py
2. Configure .env with API keys
3. Start PostgreSQL
4. Test backend startup

### Short Term (This Week):
1. Test audio file upload
2. Verify Whisper transcription
3. Verify Pyannote diarization
4. Test LLM integration
5. Test end-to-end pipeline with sample audio

### Medium Term (Next Week):
1. Test RAG embedding and search
2. Test chat functionality
3. Optimize performance
4. Add error handling edge cases
5. Test with various audio formats

### Long Term:
1. Add email notifications
2. Implement analytics
3. Add calendar integration
4. Deploy to production
5. Add authentication/authorization

## Available Resources

### Documentation
- [Whisper Docs](https://github.com/openai/whisper)
- [Pyannote Tutorial](https://github.com/pyannote/pyannote-audio)
- [FastAPI Guide](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)

### API Documentation (Once Running)
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Test Files
Create `test_data/` directory with sample audio files:
- Short audio (30 seconds): For quick testing
- Medium audio (3-5 minutes): For feature testing
- Long audio (30+ minutes): For performance testing

## Getting Help

If you encounter issues:

1. **Check Logs**:
   - Backend: stdout/stderr from uvicorn
   - Frontend: Streamlit terminal output
   - Database: PostgreSQL logs

2. **Review Configuration**:
   - `.env` file (API keys, database URL)
   - `config/settings.py` (model names, sizes)

3. **Test Individual Components**:
   - Test database: `python -c "from models import init_db; init_db()"`
   - Test API: http://localhost:8000/health
   - Test Whisper: See test_models.py above

4. **Check Dependencies**:
   - `pip list | grep -E "whisper|pyannote|fastapi|streamlit"`
   - Ensure all versions match requirements.txt

## 📊 Success Metrics

Once everything is working, you should be able to:

✅ Upload MP3/WAV/MP4 files via Streamlit
✅ See processing progress in backend logs
✅ View complete transcript with speaker names
✅ See extracted summaries and action items
✅ Search previous meetings using natural language
✅ View analytics and statistics
✅ Access API docs at /docs

---

**You're ready to build! Let me know if you get stuck on any phase.** 🎉
