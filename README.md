# 🎯 AI Interview Coach

> A production-ready, AI-powered interview preparation platform built with FastAPI, Streamlit, spaCy, Sentence Transformers, and Whisper.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                          │
│               Streamlit UI  (frontend/app.py)                   │
│  Resume Upload │ Skill Gap │ Interview │ Speech │ Dashboard     │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP (REST)
┌──────────────────────────▼──────────────────────────────────────┐
│                       API LAYER                                  │
│                  FastAPI  (backend/main.py)                     │
│  /resume/*  │  /skill-gap/*  │  /interview/*  │  /speech/*     │
│  /dashboard/*                                                   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ function calls
┌──────────────────────────▼──────────────────────────────────────┐
│                    SERVICE LAYER                                 │
│  resume_service.py   → PDF extraction + spaCy skill tagging     │
│  skill_gap_service.py → Sentence Transformer semantic matching  │
│  interview_service.py → Q generation + answer scoring           │
│  speech_service.py   → Whisper STT + filler word analysis       │
└──────────────────────────┬──────────────────────────────────────┘
                           │ SQL queries
┌──────────────────────────▼──────────────────────────────────────┐
│                      DATA LAYER                                  │
│               SQLite  (database/db.sqlite3)                     │
│  resumes │ skills │ skill_gaps │ interview_sessions             │
│  interview_answers │ evaluations │ speech_analysis              │
└─────────────────────────────────────────────────────────────────┘
```

### Data Flow

```
PDF Upload
  → PyPDF2 extracts raw text
  → spaCy tokenises + lemmatises
  → SKILL_DB n-gram matching → skills[]
  → stored in resumes + skills tables

Skill Gap
  → candidate skills loaded from DB
  → Sentence Transformer encodes both lists
  → cosine similarity matrix computed
  → matched / missing skill lists derived
  → match_score = matched / required * 100

Interview
  → role-specific question bank sampled
  → candidate types answers
  → evaluation: length score + semantic similarity + keyword bonus
  → score (0–100), feedback, suggestions stored

Speech
  → Whisper transcribes audio → text
  → regex filler word detection
  → type-token ratio + filler density → confidence score

Dashboard
  → aggregate SQL queries across all tables
  → Plotly charts rendered in Streamlit
```

---

## 📁 Project Structure

```
ai-interview-coach/
│
├── backend/
│   ├── main.py                    # FastAPI app, CORS, startup
│   ├── routes/
│   │   ├── resume_routes.py       # POST /resume/upload, GET /resume/{id}
│   │   ├── interview_routes.py    # /interview/* endpoints
│   │   └── speech_routes.py      # /speech/*, /dashboard/summary
│   ├── services/
│   │   ├── resume_service.py      # PDF + spaCy skill extraction
│   │   ├── skill_gap_service.py   # Sentence Transformer gap analysis
│   │   ├── interview_service.py   # Q generation + answer evaluation
│   │   └── speech_service.py      # Whisper STT + filler detection
│   ├── models/
│   │   └── database.py            # SQLite schema + connection
│   └── utils/
│       └── helpers.py             # Shared utility functions
│
├── frontend/
│   └── app.py                     # Streamlit multi-page UI
│
├── database/
│   └── db.sqlite3                 # Created automatically on first run
│
├── requirements.txt
└── README.md
```

---

## 🗄️ Database Schema

```sql
-- Uploaded resumes
CREATE TABLE resumes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    filename    TEXT NOT NULL,
    raw_text    TEXT NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Skills extracted per resume
CREATE TABLE skills (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    skill     TEXT NOT NULL
);

-- Skill gap analysis results
CREATE TABLE skill_gaps (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id       INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    job_role        TEXT NOT NULL,
    matched_skills  TEXT NOT NULL,   -- JSON list
    missing_skills  TEXT NOT NULL,   -- JSON list
    match_score     REAL NOT NULL,
    analyzed_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Interview sessions
CREATE TABLE interview_sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    resume_id   INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
    job_role    TEXT NOT NULL,
    questions   TEXT NOT NULL,       -- JSON list of {type, question}
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Candidate answers
CREATE TABLE interview_answers (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id  INTEGER NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
    question    TEXT NOT NULL,
    answer      TEXT NOT NULL,
    answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- AI evaluations of answers
CREATE TABLE evaluations (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    answer_id    INTEGER NOT NULL REFERENCES interview_answers(id) ON DELETE CASCADE,
    score        REAL NOT NULL,
    feedback     TEXT NOT NULL,
    suggestions  TEXT NOT NULL,    -- JSON list
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Whisper speech analyses
CREATE TABLE speech_analysis (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id       INTEGER REFERENCES interview_sessions(id) ON DELETE SET NULL,
    transcript       TEXT NOT NULL,
    filler_words     TEXT NOT NULL,  -- JSON {word: count}
    confidence_score REAL NOT NULL,
    word_count       INTEGER NOT NULL,
    analyzed_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## ⚙️ Prerequisites

| Requirement | Version |
|---|---|
| Python | 3.10+ |
| pip | latest |
| ffmpeg | system-level (for Whisper audio processing) |

### Install ffmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install -y ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html and add to PATH
```

---

## 🚀 Setup & Run

### 1. Clone the repository

```bash
git clone https://github.com/yourname/ai-interview-coach.git
cd ai-interview-coach
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

This installs FastAPI, Streamlit, spaCy, Sentence Transformers, Whisper, PyPDF2, Plotly, and all other dependencies.

### 4. Download the spaCy language model

```bash
python -m spacy download en_core_web_sm
```

### 5. Start the FastAPI backend

```bash
uvicorn backend.main:app --reload --port 8000
```

The API will be available at:
- **API Root:** http://localhost:8000
- **Interactive Docs (Swagger):** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### 6. Start the Streamlit frontend (new terminal)

```bash
streamlit run frontend/app.py
```

The UI will open automatically at **http://localhost:8501**

---

## 📖 Usage Guide

### Resume Analysis
1. Open the **Resume Analyser** tab
2. Upload a PDF resume (max 10 MB)
3. Click **Analyse Resume**
4. View extracted skills and resume ID

### Skill Gap Analysis
1. First complete Resume Analysis (step above)
2. Open **Skill Gap** tab
3. Select your target job role
4. Click **Analyse Gap**
5. Review matched/missing skills and your match score gauge

### Interview Simulation
1. Open **Interview Simulator**
2. Select job role, adjust HR/Technical question counts
3. Click **Start Interview Session**
4. Answer each question in the text area and submit
5. After all questions, click **Evaluate All Answers** for AI feedback

### Speech Analysis
1. Record yourself answering an interview question (any audio recorder)
2. Open **Speech Analysis** tab
3. Upload the audio file
4. View transcript, filler word frequency chart, and confidence score

### Dashboard
- Open the **Dashboard** tab at any time to see aggregate analytics across all your sessions

---

## 🔌 API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| POST | `/resume/upload` | Upload PDF, extract skills |
| GET | `/resume/{id}` | Get resume by ID |
| POST | `/skill-gap/analyse` | Run skill gap analysis |
| GET | `/skill-gap/{id}` | Get saved gap analysis |
| POST | `/interview/start` | Generate interview questions |
| POST | `/interview/answer` | Submit an answer |
| POST | `/interview/evaluate` | Evaluate a single answer |
| POST | `/interview/evaluate-bulk` | Evaluate all session answers |
| GET | `/interview/session/{id}` | Get full session details |
| GET | `/interview/history` | List all sessions |
| POST | `/speech/analyse` | Transcribe + analyse audio |
| GET | `/speech/{id}` | Get speech analysis by ID |
| GET | `/dashboard/summary` | Aggregate analytics data |
| GET | `/health` | Health check |

---

## 🧩 Extending the System

**Add a new job role:**  
Edit `ROLE_SKILLS` in `backend/services/skill_gap_service.py` and `TECHNICAL_QUESTIONS` in `backend/services/interview_service.py`.

**Add skills to detection:**  
Edit `SKILL_DB` set in `backend/services/resume_service.py`.

**Change Whisper model size:**  
Edit `whisper.load_model("base")` in `backend/services/speech_service.py`. Options: `tiny`, `base`, `small`, `medium`, `large`.

**Change Sentence Transformer model:**  
Edit `SentenceTransformer("all-MiniLM-L6-v2")`. Larger models give higher accuracy.

---

## ⚡ Performance Notes

- The first run downloads the Sentence Transformer model (~90 MB) and Whisper model (~150 MB). Subsequent runs load from cache.
- Whisper `base` processes ~1 minute of audio in ~10–30 seconds on CPU. Use `small` or `medium` for higher accuracy.
- spaCy `en_core_web_sm` is fast and sufficient for skill extraction.

---

## 🎨 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit, Plotly |
| Backend API | FastAPI, Uvicorn |
| NLP | spaCy (en_core_web_sm) |
| Semantic Similarity | Sentence Transformers (all-MiniLM-L6-v2) |
| Speech-to-Text | OpenAI Whisper (base) |
| PDF Parsing | PyPDF2 |
| Database | SQLite |
| HTTP Client | Requests |

---

## 📜 License

MIT License — free to use, modify, and distribute.

---

*Built as a full-stack AI engineering showcase project.*
