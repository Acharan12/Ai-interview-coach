"""
AI Interview Coach — Streamlit Frontend
---------------------------------------
Run with:  streamlit run frontend/app.py

Refactored to connect directly to Services and Database without FastAPI.
"""

import os
import sys

# Resolve module imports by appending the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import io
import json
import time
from typing import Dict, List, Optional

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─── Direct Backend Imports ──────────────────────────────────────────────────
from backend.models.database import init_db, get_connection
from backend.services.resume_service import analyse_resume
from backend.services.skill_gap_service import analyse_skill_gap
from backend.services.interview_service import generate_questions, evaluate_answer
from backend.services.speech_service import analyse_speech

# Initialize SQLite database schema on startup
init_db()

# ─── Configuration ────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="PrepAI · AI Interview Preparation Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS — Modern Premium Light SaaS Theme ──────────────────────────────

st.markdown(
    """
    <style>
    /* ── Global ─────────────────────────────────────────────── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Poppins:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
    @import url('https://fonts.googleapis.com/icon?family=Material+Icons+Round');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #F8FAFC;
        color: #0F172A;
    }

    h1, h2, h3, h4, h5, h6 {
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        color: #0F172A;
    }

    /* ── Sidebar ────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%) !important;
        border-right: 1px solid #E2E8F0;
        padding-top: 10px;
    }
    section[data-testid="stSidebar"] * { 
        color: #0F172A !important; 
    }
    section[data-testid="stSidebar"] .stRadio > label { 
        color: #475569 !important; 
        font-weight: 600;
    }
    section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 12px 16px;
        margin: 6px 0;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 1px 3px rgba(0,0,0,0.02);
    }
    section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"]:hover {
        background: #F1F5F9;
        border-color: #CBD5E1;
        transform: translateX(4px);
    }
    section[data-testid="stSidebar"] .stRadio [data-baseweb="radio"][aria-checked="true"] {
        background: #F3E8FF;
        border-color: #C084FC;
        box-shadow: 0 4px 12px rgba(139, 92, 246, 0.08);
    }

    /* ── Main content area ──────────────────────────────────── */
    .main .block-container {
        padding: 2.5rem 3.5rem;
        max-width: 1200px;
    }

    /* ── Page header ────────────────────────────────────────── */
    .page-header {
        background: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 100%);
        border: 1px solid #E2E8F0;
        padding: 24px 32px;
        border-radius: 20px;
        margin-bottom: 32px;
        box-shadow: 0 10px 30px -15px rgba(148, 163, 184, 0.12);
        position: relative;
        overflow: hidden;
    }
    .page-header::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 6px;
        height: 100%;
        background: linear-gradient(180deg, #8B5CF6 0%, #38BDF8 100%);
    }
    .page-header h1 { 
        margin: 0; 
        font-size: 2rem; 
        font-weight: 700; 
        background: linear-gradient(135deg, #0F172A 0%, #334155 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .page-header p { 
        margin: 8px 0 0; 
        color: #475569; 
        font-size: 0.95rem; 
        font-weight: 400;
    }

    /* ── Glassmorphism Section Cards ───────────────────────── */
    .dashboard-card {
        background: rgba(255, 255, 255, 0.75);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 20px;
        padding: 26px 30px;
        box-shadow: 0 8px 32px 0 rgba(148, 163, 184, 0.04), 0 1px 3px 0 rgba(148, 163, 184, 0.02);
        margin-bottom: 24px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .dashboard-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px -10px rgba(148, 163, 184, 0.12), 0 1px 4px 0 rgba(148, 163, 184, 0.02);
        border-color: rgba(139, 92, 246, 0.2);
    }
    .card-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.12rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .card-title span.material-icons-round {
        font-size: 22px;
        vertical-align: middle;
    }

    /* ── Metric cards ───────────────────────────────────────── */
    .metric-card {
        background: #FFFFFF;
        border: 1px solid #F1F5F9;
        border-radius: 18px;
        padding: 24px;
        box-shadow: 0 4px 20px -2px rgba(148, 163, 184, 0.08);
        transition: all 0.3s ease;
        display: flex;
        flex-direction: column;
        position: relative;
        overflow: hidden;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px -5px rgba(148, 163, 184, 0.12);
    }
    .metric-card::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        height: 4px;
        background: #E2E8F0;
    }
    .metric-card.violet::after { background: #8B5CF6; }
    .metric-card.blue::after { background: #38BDF8; }
    .metric-card.teal::after { background: #14B8A6; }
    .metric-card.coral::after { background: #F87171; }

    .metric-value { 
        font-family: 'Manrope', sans-serif;
        font-size: 2.2rem; 
        font-weight: 800; 
        color: #0F172A; 
        line-height: 1.1;
    }
    .metric-label { 
        font-size: 0.8rem; 
        color: #64748B; 
        font-weight: 600;
        margin-top: 6px; 
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* ── Skill badges ───────────────────────────────────────── */
    .skill-badge {
        display: inline-flex;
        align-items: center;
        background: #F1F5F9;
        color: #475569;
        border: 1px solid #E2E8F0;
        border-radius: 100px;
        padding: 6px 14px;
        font-size: 0.8rem;
        font-weight: 6500;
        margin: 4px;
        transition: all 0.2s ease;
    }
    .skill-badge:hover {
        background: #E2E8F0;
        transform: scale(1.03);
    }
    .skill-badge.matched {
        background: #ECFDF5;
        color: #047857;
        border-color: #A7F3D0;
    }
    .skill-badge.matched:hover { background: #D1FAE5; }
    .skill-badge.missing {
        background: #FEF2F2;
        color: #B91C1C;
        border-color: #FCA5A5;
    }
    .skill-badge.missing:hover { background: #FEE2E2; }

    /* ── Score display text styles ──────────────────────────── */
    .score-excellent { color: #10B981; font-weight: 700; font-family: 'Manrope', sans-serif; }
    .score-good      { color: #3B82F6; font-weight: 700; font-family: 'Manrope', sans-serif; }
    .score-average   { color: #F59E0B; font-weight: 700; font-family: 'Manrope', sans-serif; }
    .score-poor      { color: #EF4444; font-weight: 700; font-family: 'Manrope', sans-serif; }

    /* ── Custom SVG circular container ──────────────────────── */
    .circular-progress-container {
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 10px;
    }

    /* ── Progress bar coverage style ────────────────────────── */
    .progress-bar-wrapper {
        margin: 16px 0;
    }
    .progress-bar-label-container {
        display: flex;
        justify-content: space-between;
        font-size: 0.85rem;
        font-weight: 600;
        color: #475569;
        margin-bottom: 6px;
    }
    .progress-bar-outer {
        background: #E2E8F0;
        border-radius: 100px;
        height: 10px;
        overflow: hidden;
        position: relative;
    }
    .progress-bar-inner {
        border-radius: 100px;
        height: 100%;
        transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .progress-bar-inner.matched { background: linear-gradient(90deg, #10B981 0%, #059669 100%); }
    .progress-bar-inner.missing { background: linear-gradient(90deg, #EF4444 0%, #DC2626 100%); }

    /* ── Question cards ─────────────────────────────────────── */
    .question-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(148, 163, 184, 0.04);
        position: relative;
        overflow: hidden;
    }
    .question-card::before {
        content: '';
        position: absolute;
        left: 0;
        top: 0;
        height: 100%;
        width: 4px;
        background: #8B5CF6;
    }
    .question-card.tech::before { background: #38BDF8; }
    .question-card.hr::before { background: #8B5CF6; }

    .question-type-badge {
        display: inline-block;
        padding: 4px 10px;
        font-size: 0.72rem;
        font-weight: 700;
        border-radius: 6px;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .question-type-badge.hr { background: #F3E8FF; color: #8B5CF6; }
    .question-type-badge.tech { background: #E0F2FE; color: #0369A1; }

    .question-text { 
        font-family: 'Inter', sans-serif;
        font-size: 1.05rem; 
        color: #1E293B; 
        font-weight: 500;
        margin-top: 10px; 
        line-height: 1.5;
    }

    /* ── Audio Upload Box styling ───────────────────────────── */
    .upload-box {
        border: 2px dashed #CBD5E1;
        border-radius: 16px;
        padding: 32px 20px;
        text-align: center;
        background: rgba(255, 255, 255, 0.5);
        transition: all 0.25s ease;
        cursor: pointer;
    }
    .upload-box:hover {
        border-color: #8B5CF6;
        background: rgba(243, 232, 255, 0.2);
    }
    .upload-icon {
        font-size: 2.5rem;
        color: #94A3B8;
        margin-bottom: 8px;
    }

    /* ── Custom Button Styling override ─────────────────────── */
    .stButton > button {
        background: linear-gradient(135deg, #8B5CF6 0%, #7C3AED 100%) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 28px !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        font-family: 'Poppins', sans-serif !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(139, 92, 246, 0.25) !important;
        width: 100% !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(139, 92, 246, 0.4) !important;
        background: linear-gradient(135deg, #9F67FF 0%, #8B5CF6 100%) !important;
    }
    .stButton > button:active {
        transform: translateY(0px) !important;
    }

    /* ── Progress bar ───────────────────────────────────────── */
    .stProgress > div > div { 
        background: linear-gradient(90deg, #8B5CF6 0%, #38BDF8 100%); 
        border-radius: 10px;
        height: 8px;
    }

    /* ── Tabs ───────────────────────────────────────────────── */
    .stTabs [data-baseweb="tab"] {
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 0.95rem;
        color: #64748B !important;
        padding: 10px 18px;
        border-radius: 8px 8px 0 0;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #8B5CF6 !important;
        background: #F8FAFC;
    }
    .stTabs [aria-selected="true"] {
        color: #8B5CF6 !important;
        border-bottom: 2.5px solid #8B5CF6 !important;
    }

    /* ── Input fields ───────────────────────────────────────── */
    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stTextArea textarea {
        border-radius: 12px;
        border: 1.5px solid #E2E8F0;
        background-color: #FFFFFF;
        color: #0F172A;
        font-family: 'Inter', sans-serif;
        padding: 10px 14px;
        transition: all 0.2s ease;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea textarea:focus {
        border-color: #8B5CF6;
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.15);
    }

    /* ── Feedback Box ───────────────────────────────────────── */
    .feedback-box {
        background: #F0FDF4;
        border: 1px solid #A7F3D0;
        border-radius: 16px;
        padding: 20px 24px;
        margin-top: 16px;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.04);
    }
    .suggestion-box {
        background: #FFF7ED;
        border: 1px solid #FED7AA;
        border-radius: 16px;
        padding: 20px 24px;
        margin-top: 12px;
        box-shadow: 0 4px 15px rgba(245, 158, 11, 0.04);
    }
    .feedback-header {
        font-family: 'Poppins', sans-serif;
        font-weight: 600;
        font-size: 1rem;
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 10px;
    }
    .feedback-header.success { color: #047857; }
    .feedback-header.warning { color: #C2410C; }

    /* ── Animations ─────────────────────────────────────────── */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animated-element {
        animation: fadeIn 0.4s ease forwards;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Local API Dispatchers (Replaces HTTP requests layer) ────────────────────

def api_get(path: str) -> Optional[Dict]:
    try:
        # Handle GET /resume/{id}
        if path.startswith("/resume/") and path != "/resume/upload":
            resume_id = int(path.split("/")[-1])
            conn = get_connection()
            try:
                row = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
                if not row:
                    st.error("Resume not found.")
                    return None
                skills_rows = conn.execute(
                    "SELECT skill FROM skills WHERE resume_id = ?", (resume_id,)
                ).fetchall()
                skills = [r["skill"] for r in skills_rows]
                return {
                    "id": row["id"],
                    "filename": row["filename"],
                    "skills": skills,
                    "raw_text_preview": row["raw_text"][:500],
                }
            finally:
                conn.close()

        # Handle GET /dashboard/summary
        elif path == "/dashboard/summary":
            conn = get_connection()
            try:
                total_resumes = conn.execute("SELECT COUNT(*) AS c FROM resumes").fetchone()["c"]
                total_sessions = conn.execute(
                    "SELECT COUNT(*) AS c FROM interview_sessions"
                ).fetchone()["c"]

                # Average interview score
                avg_row = conn.execute(
                    "SELECT AVG(score) AS avg_score FROM evaluations"
                ).fetchone()
                avg_score = round(avg_row["avg_score"] or 0, 1)

                # All evaluations with question context
                evals = conn.execute(
                    """SELECT e.score, e.feedback, ia.question, ia.session_id,
                              s.job_role, e.evaluated_at
                       FROM evaluations e
                       JOIN interview_answers ia ON ia.id = e.answer_id
                       JOIN interview_sessions s ON s.id = ia.session_id
                       ORDER BY e.evaluated_at DESC
                       LIMIT 100"""
                ).fetchall()

                # All skill gap analyses
                gaps = conn.execute(
                    """SELECT job_role, match_score, matched_skills, missing_skills, analyzed_at
                       FROM skill_gaps
                       ORDER BY analyzed_at DESC
                       LIMIT 50"""
                ).fetchall()

                # Recent speech analyses
                speech_rows = conn.execute(
                    """SELECT confidence_score, filler_words, word_count, analyzed_at
                       FROM speech_analysis
                       ORDER BY analyzed_at DESC
                       LIMIT 20"""
                ).fetchall()

                return {
                    "total_resumes": total_resumes,
                    "total_sessions": total_sessions,
                    "average_interview_score": avg_score,
                    "evaluations": [dict(e) for e in evals],
                    "skill_gaps": [
                        {
                            **dict(g),
                            "matched_skills": json.loads(g["matched_skills"]),
                            "missing_skills": json.loads(g["missing_skills"]),
                        }
                        for g in gaps
                    ],
                    "speech_analyses": [
                        {
                            **dict(s),
                            "filler_words": json.loads(s["filler_words"]),
                        }
                        for s in speech_rows
                    ],
                }
            finally:
                conn.close()

        else:
            st.error(f"Unknown GET path: {path}")
            return None

    except Exception as e:
        st.error(f"Local API GET Error: {e}")
        return None


def api_post(path: str, json_data: dict = None, files=None, data=None) -> Optional[Dict]:
    try:
        # Handle POST /resume/upload
        if path == "/resume/upload":
            if not files or "file" not in files:
                st.error("No file provided for upload.")
                return None
            filename, file_bytes, _ = files["file"]
            
            with st.spinner("Initializing AI Parsing Engine (spaCy)..."):
                raw_text, skills = analyse_resume(file_bytes, filename)
            
            conn = get_connection()
            try:
                cur = conn.execute(
                    "INSERT INTO resumes (filename, raw_text) VALUES (?, ?)",
                    (filename, raw_text),
                )
                resume_id = cur.lastrowid
                conn.executemany(
                    "INSERT INTO skills (resume_id, skill) VALUES (?, ?)",
                    [(resume_id, s) for s in skills],
                )
                conn.commit()
            finally:
                conn.close()

            return {
                "id": resume_id,
                "filename": filename,
                "skills": skills,
                "raw_text_preview": raw_text[:500],
            }

        # Handle POST /skill-gap/analyse
        elif path == "/skill-gap/analyse":
            resume_id = json_data["resume_id"]
            job_role = json_data["job_role"]
            
            conn = get_connection()
            try:
                skills_rows = conn.execute(
                    "SELECT skill FROM skills WHERE resume_id = ?", (resume_id,)
                ).fetchall()
                candidate_skills = [r["skill"] for r in skills_rows]
                
                with st.spinner("Initializing Semantic Matching Engine (SentenceTransformers)..."):
                    result = analyse_skill_gap(candidate_skills, job_role)
                
                cur = conn.execute(
                    """INSERT INTO skill_gaps
                       (resume_id, job_role, matched_skills, missing_skills, match_score)
                       VALUES (?, ?, ?, ?, ?)""",
                    (
                        resume_id,
                        job_role,
                        json.dumps(result["matched_skills"]),
                        json.dumps(result["missing_skills"]),
                        result["match_score"],
                    ),
                )
                gap_id = cur.lastrowid
                conn.commit()
            finally:
                conn.close()

            return {
                "id": gap_id,
                "resume_id": resume_id,
                "job_role": job_role,
                "matched_skills": result["matched_skills"],
                "missing_skills": result["missing_skills"],
                "match_score": result["match_score"],
            }

        # Handle POST /interview/start
        elif path == "/interview/start":
            job_role = json_data["job_role"]
            resume_id = json_data.get("resume_id")
            num_hr = json_data.get("num_hr", 4)
            num_tech = json_data.get("num_tech", 6)
            
            questions = generate_questions(job_role, num_hr, num_tech)
            
            conn = get_connection()
            try:
                cur = conn.execute(
                    "INSERT INTO interview_sessions (resume_id, job_role, questions) VALUES (?, ?, ?)",
                    (resume_id, job_role, json.dumps(questions)),
                )
                session_id = cur.lastrowid
                conn.commit()
            finally:
                conn.close()

            return {
                "session_id": session_id,
                "job_role": job_role,
                "questions": questions,
            }

        # Handle POST /interview/answer
        elif path == "/interview/answer":
            session_id = json_data["session_id"]
            question = json_data["question"]
            answer = json_data["answer"]
            
            conn = get_connection()
            try:
                # Verify session exists
                session = conn.execute(
                    "SELECT id FROM interview_sessions WHERE id = ?", (session_id,)
                ).fetchone()
                if not session:
                    st.error("Interview session not found.")
                    return None
                
                cur = conn.execute(
                    "INSERT INTO interview_answers (session_id, question, answer) VALUES (?, ?, ?)",
                    (session_id, question, answer),
                )
                answer_id = cur.lastrowid
                conn.commit()
            finally:
                conn.close()

            return {"answer_id": answer_id}

        # Handle POST /interview/evaluate-bulk
        elif path.startswith("/interview/evaluate-bulk"):
            parts = path.split("?session_id=")
            session_id = int(parts[1]) if len(parts) > 1 else None
            if not session_id:
                st.error("No session_id provided for bulk evaluation.")
                return None
                
            conn = get_connection()
            try:
                answers = conn.execute(
                    """SELECT ia.* FROM interview_answers ia
                       LEFT JOIN evaluations e ON e.answer_id = ia.id
                       WHERE ia.session_id = ? AND e.id IS NULL""",
                    (session_id,),
                ).fetchall()

                results = []
                for ans in answers:
                    with st.spinner(f"Evaluating answer to: '{ans['question'][:40]}...'"):
                        result = evaluate_answer(ans["question"], ans["answer"])
                    conn.execute(
                        "INSERT INTO evaluations (answer_id, score, feedback, suggestions) VALUES (?, ?, ?, ?)",
                        (ans["id"], result["score"], result["feedback"], json.dumps(result["suggestions"])),
                    )
                    results.append({"answer_id": ans["id"], **result})
                conn.commit()
            finally:
                conn.close()

            return {"evaluations": results}

        # Handle POST /speech/analyse
        elif path == "/speech/analyse":
            if not files or "file" not in files:
                st.error("No audio file provided.")
                return None
            filename, file_bytes, _ = files["file"]
            
            # Retrieve session_id from form data
            session_id = data.get("session_id") if data else None
            
            ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ".wav"
            
            with st.spinner("Initializing Speech Transcriber (Whisper)..."):
                result = analyse_speech(file_bytes, ext)
            
            conn = get_connection()
            try:
                cur = conn.execute(
                    """INSERT INTO speech_analysis
                       (session_id, transcript, filler_words, confidence_score, word_count)
                       VALUES (?, ?, ?, ?, ?)""",
                    (
                        session_id,
                        result["transcript"],
                        json.dumps(result["filler_words"]),
                        result["confidence_score"],
                        result["word_count"],
                    ),
                )
                analysis_id = cur.lastrowid
                conn.commit()
            finally:
                conn.close()

            return {
                "id": analysis_id,
                "transcript": result["transcript"],
                "filler_words": result["filler_words"],
                "confidence_score": result["confidence_score"],
                "word_count": result["word_count"],
            }

        else:
            st.error(f"Unknown POST path: {path}")
            return None

    except Exception as e:
        st.error(f"Local API POST Error: {e}")
        return None


def score_color_class(score: float) -> str:
    if score >= 80:
        return "score-excellent"
    elif score >= 60:
        return "score-good"
    elif score >= 35:
        return "score-average"
    return "score-poor"


def render_header(title: str, subtitle: str = ""):
    st.markdown(
        f"""<div class="page-header animated-element">
            <h1>{title}</h1>
            {'<p>' + subtitle + '</p>' if subtitle else ''}
        </div>""",
        unsafe_allow_html=True,
    )


def render_skill_badges(skills: List[str], variant: str = "default") -> str:
    css_class = {"default": "skill-badge", "missing": "skill-badge missing", "matched": "skill-badge matched"}[variant]
    return " ".join(f'<span class="{css_class}">{s}</span>' for s in skills)


def render_circular_progress(score: float, label: str, size: int = 140, color: str = "#8B5CF6") -> str:
    """Render a premium circular progress indicator using SVG."""
    radius = 50
    center = 60
    stroke_width = 8
    circumference = 2 * 3.14159265 * radius
    dashoffset = circumference - (min(score, 100.0) / 100.0) * circumference
    
    return f"""
    <div class="circular-progress-container animated-element">
        <svg width="{size}" height="{size}" viewBox="0 0 120 120">
            <!-- Background Circle -->
            <circle cx="{center}" cy="{center}" r="{radius}" 
                    stroke="#F1F5F9" stroke-width="{stroke_width}" fill="transparent" />
            <!-- Progress Circle -->
            <circle cx="{center}" cy="{center}" r="{radius}" 
                    stroke="{color}" stroke-width="{stroke_width}" fill="transparent"
                    stroke-dasharray="{circumference}" stroke-dashoffset="{dashoffset}"
                    stroke-linecap="round" transform="rotate(-90 {center} {center})"
                    style="transition: stroke-dashoffset 0.8s ease-in-out;" />
            <!-- Score Text -->
            <text x="{center}" y="{center - 2}" text-anchor="middle" dominant-baseline="middle"
                  font-family="'Manrope', sans-serif" font-weight="800" font-size="20px" fill="#0F172A">
                {score:.0f}%
            </text>
            <!-- Label Text -->
            <text x="{center}" y="{center + 18}" text-anchor="middle" dominant-baseline="middle"
                  font-family="'Inter', sans-serif" font-weight="600" font-size="9px" fill="#64748B" letter-spacing="0.5px">
                {label.upper()}
            </text>
        </svg>
    </div>
    """


# ─── Page: Resume Analyser ────────────────────────────────────────────────────

def page_resume():
    render_header("Resume Analyser", "Upload your PDF resume to extract skills and profile your professional expertise.")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">cloud_upload</span> Upload Resume (PDF)</div>',
            unsafe_allow_html=True,
        )
        
        # Guide text if no file uploaded
        if "resume_id" not in st.session_state:
            st.markdown(
                """
                <div class="upload-box" style="margin-bottom: 20px;">
                    <div class="upload-icon"><span class="material-icons-round" style="font-size: 40px; color: #8B5CF6;">picture_as_pdf</span></div>
                    <div style="font-weight: 600; font-size: 0.95rem; color: #0F172A; margin-bottom: 4px;">Drag and drop your PDF resume here</div>
                    <div style="font-size: 0.8rem; color: #64748B;">Supported format: PDF (Max 10MB)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            
        uploaded = st.file_uploader("Choose a PDF file", type=["pdf"], label_visibility="collapsed")

        if uploaded:
            st.markdown(
                f"""
                <div style="background: rgba(56, 189, 248, 0.08); border: 1px solid rgba(56, 189, 248, 0.2); border-radius: 12px; padding: 12px 16px; margin: 12px 0 20px; display: flex; align-items: center; gap: 10px;">
                    <span class="material-icons-round" style="color: #38BDF8; font-size: 24px;">description</span>
                    <div style="flex-grow: 1;">
                        <div style="font-size: 0.88rem; font-weight: 600; color: #0F172A; word-break: break-all;">{uploaded.name}</div>
                        <div style="font-size: 0.78rem; color: #64748B;">{len(uploaded.getvalue()) // 1024} KB</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            if st.button("Analyse Resume", use_container_width=True):
                with st.spinner("Analyzing profile & extracting skills…"):
                    result = api_post(
                        "/resume/upload",
                        files={"file": (uploaded.name, uploaded.getvalue(), "application/pdf")},
                    )
                if result:
                    st.session_state["resume_id"] = result["id"]
                    st.session_state["resume_skills"] = result["skills"]
                    st.session_state["resume_filename"] = result["filename"]
                    st.toast("Resume parsed successfully!")
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

        # Preview text
        if "resume_id" in st.session_state and uploaded:
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title"><span class="material-icons-round" style="color:#38BDF8">preview</span> Resume Preview</div>',
                unsafe_allow_html=True,
            )
            with st.expander("Show extracted text preview"):
                data = api_get(f"/resume/{st.session_state['resume_id']}")
                if data:
                    st.text(data["raw_text_preview"] + "\n…")
            st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if "resume_skills" in st.session_state:
            skills = st.session_state["resume_skills"]
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                f'<div class="card-title"><span class="material-icons-round" style="color:#14B8A6">psychology</span> Skills Detected ({len(skills)})</div>',
                unsafe_allow_html=True,
            )

            # Progress bar
            st.progress(min(len(skills) / 30, 1.0))
            st.caption(f"{len(skills)} of 30+ recommended skills detected")

            # Badges
            st.markdown(render_skill_badges(skills), unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            # Quick metrics
            cols = st.columns(2)
            with cols[0]:
                st.markdown(
                    f'<div class="metric-card blue animated-element">'
                    f'<div class="metric-value">{len(skills)}</div>'
                    f'<div class="metric-label">Skills Found</div></div>',
                    unsafe_allow_html=True,
                )
            with cols[1]:
                st.markdown(
                    f'<div class="metric-card violet animated-element">'
                    f'<div class="metric-value">#{st.session_state["resume_id"]}</div>'
                    f'<div class="metric-label">Resume ID</div></div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="dashboard-card animated-element" style="text-align:center;color:#94A3B8;padding:48px 24px;">'
                '<span class="material-icons-round" style="font-size:3.5rem;color:#CBD5E1;margin-bottom:12px;">account_box</span>'
                '<p style="color:#64748B;font-weight:500;font-size:0.95rem;">Upload a PDF resume to view your automatically generated skill profile.</p>'
                '</div>',
                unsafe_allow_html=True,
            )


# ─── Page: Skill Gap Analysis ─────────────────────────────────────────────────

def page_skill_gap():
    render_header("Skill Gap Analysis", "Compare your skills against target job role requirements.")

    if "resume_id" not in st.session_state:
        st.warning("⚠️ Please analyse your resume first (Resume Analyser tab).")
        return

    col1, col2 = st.columns([1, 1.4])

    with col1:
        st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">tune</span> Configure Target Role</div>',
            unsafe_allow_html=True,
        )

        roles = [
            "Software Engineer", "Data Scientist", "Frontend Developer",
            "Backend Developer", "DevOps Engineer", "Machine Learning Engineer",
            "Full Stack Developer", "Data Analyst", "Product Manager",
        ]
        job_role = st.selectbox("Select Target Job Role", roles)

        st.markdown(
            f"""
            <div style="background:#F8FAFC; border:1px solid #E2E8F0; border-radius:12px; padding:12px 16px; margin:16px 0 20px;">
                <div style="font-size:0.8rem; color:#64748B; font-weight:600;">ACTIVE RESUME PROFILE</div>
                <div style="font-size:0.9rem; color:#0F172A; font-weight:700; margin-top:4px; display:flex; align-items:center; gap:6px;">
                    <span class="material-icons-round" style="font-size:16px; color:#8B5CF6;">attachment</span>
                    {st.session_state.get('resume_filename', 'Resume PDF')}
                </div>
                <div style="font-size:0.75rem; color:#64748B; margin-top:4px;">ID #{st.session_state['resume_id']} · {len(st.session_state.get('resume_skills', []))} skills loaded</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("Analyse Gap", use_container_width=True):
            with st.spinner("Running semantic skill matching…"):
                result = api_post(
                    "/skill-gap/analyse",
                    json_data={"resume_id": st.session_state["resume_id"], "job_role": job_role},
                )
            if result:
                st.session_state["gap_result"] = result
                st.session_state["gap_role"] = job_role
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if "gap_result" in st.session_state:
            gap = st.session_state["gap_result"]
            score = gap["match_score"]

            # Circular Score Gauge
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title"><span class="material-icons-round" style="color:#14B8A6">donut_large</span> Match & Coverage Score</div>',
                unsafe_allow_html=True,
            )
            
            color_gauge = "#10B981" if score >= 70 else ("#F59E0B" if score >= 40 else "#EF4444")
            circ_html = render_circular_progress(score, "Job Fit Score", size=140, color=color_gauge)
            st.markdown(circ_html, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            # Skills comparison
            tab1, tab2 = st.tabs(["✅ Matched Skills", "❌ Missing Skills"])
            with tab1:
                st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
                if gap["matched_skills"]:
                    st.markdown(render_skill_badges(gap["matched_skills"], "matched"), unsafe_allow_html=True)
                else:
                    st.info("No matching skills found.")
                st.markdown("</div>", unsafe_allow_html=True)
            with tab2:
                st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
                if gap["missing_skills"]:
                    st.markdown(render_skill_badges(gap["missing_skills"], "missing"), unsafe_allow_html=True)
                    st.caption("💡 Focus on learning these to improve your match score.")
                else:
                    st.success("🎉 You have all required skills!")
                st.markdown("</div>", unsafe_allow_html=True)

            # Horizontal match bar charts
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title"><span class="material-icons-round" style="color:#38BDF8">bar_chart</span> Skills Coverage</div>',
                unsafe_allow_html=True,
            )
            
            total_skills = len(gap["matched_skills"]) + len(gap["missing_skills"])
            matched_pct = (len(gap["matched_skills"]) / max(total_skills, 1)) * 100
            missing_pct = (len(gap["missing_skills"]) / max(total_skills, 1)) * 100
            
            st.markdown(
                f"""
                <div class="progress-bar-wrapper">
                    <div class="progress-bar-label-container">
                        <span>Matched Skills ({len(gap["matched_skills"])})</span>
                        <span>{matched_pct:.0f}%</span>
                    </div>
                    <div class="progress-bar-outer">
                        <div class="progress-bar-inner matched" style="width: {matched_pct}%;"></div>
                    </div>
                </div>
                
                <div class="progress-bar-wrapper">
                    <div class="progress-bar-label-container">
                        <span>Missing Skills ({len(gap["missing_skills"])})</span>
                        <span>{missing_pct:.0f}%</span>
                    </div>
                    <div class="progress-bar-outer">
                        <div class="progress-bar-inner missing" style="width: {missing_pct}%;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="dashboard-card animated-element" style="text-align:center;color:#94A3B8;padding:48px 24px;">'
                '<span class="material-icons-round" style="font-size:3.5rem;color:#CBD5E1;margin-bottom:12px;">radar</span>'
                '<p style="color:#64748B;font-weight:500;font-size:0.95rem;">Select a target role and run analysis to calculate your automated job match score.</p>'
                '</div>',
                unsafe_allow_html=True,
            )


# ─── Page: Interview Simulator ────────────────────────────────────────────────

def page_interview():
    render_header("Interview Simulator", "Practice technical and HR questions under realistic conditions.")

    st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">settings</span> Session Configuration</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        roles = ["Software Engineer", "Data Scientist", "Frontend Developer",
                 "Backend Developer", "DevOps Engineer", "Machine Learning Engineer",
                 "Full Stack Developer", "Data Analyst"]
        job_role = st.selectbox("Target Role", roles, key="sim_role")
    with c2:
        num_hr = st.slider("HR Questions", 2, 6, 3)
    with c3:
        num_tech = st.slider("Technical Questions", 2, 8, 5)

    resume_id = st.session_state.get("resume_id")
    if resume_id:
        st.markdown(
            f"""
            <div style="margin-bottom: 12px; display: flex; align-items: center; gap: 6px; font-size: 0.8rem; color: #8B5CF6; font-weight: 500;">
                <span class="material-icons-round" style="font-size: 16px;">link</span>
                Linked to Resume ID #{resume_id} for personalized questions
            </div>
            """,
            unsafe_allow_html=True
        )

    if st.button("Start Interview Session", use_container_width=True):
        with st.spinner("Generating personalized questions…"):
            result = api_post(
                "/interview/start",
                json_data={
                    "job_role": job_role,
                    "resume_id": resume_id,
                    "num_hr": num_hr,
                    "num_tech": num_tech,
                },
            )
        if result:
            st.session_state["session_id"] = result["session_id"]
            st.session_state["questions"] = result["questions"]
            st.session_state["answers"] = {}
            st.session_state["evaluations"] = {}
            st.session_state["q_index"] = 0
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Active Session ────────────────────────────────────────
    if "questions" not in st.session_state:
        return

    questions = st.session_state["questions"]
    q_index = st.session_state.get("q_index", 0)
    total = len(questions)

    # Progress and Counter
    st.markdown("<br>", unsafe_allow_html=True)
    cols_prog = st.columns([5, 1])
    with cols_prog[0]:
        st.progress((q_index) / total)
    with cols_prog[1]:
        st.markdown(
            f'<div style="text-align:right; font-size:0.85rem; font-weight:600; color:#64748B; margin-top:-4px;">'
            f'Q {min(q_index + 1, total)} / {total}</div>',
            unsafe_allow_html=True,
        )

    if q_index >= total:
        st.markdown('<div class="dashboard-card animated-element" style="margin-top:16px;">', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-title" style="color:#10B981;"><span class="material-icons-round" style="color:#10B981">check_circle</span> Interview Complete!</div>',
            unsafe_allow_html=True,
        )
        st.markdown("<p style='color:#475569; font-size:0.95rem; margin-bottom: 20px;'>All questions have been answered. You can now request bulk evaluation from our AI evaluator.</p>", unsafe_allow_html=True)
        
        if st.button("Evaluate All Answers", use_container_width=True):
            with st.spinner("AI is evaluating your responses…"):
                result = api_post(
                    f"/interview/evaluate-bulk?session_id={st.session_state['session_id']}"
                )
            if result:
                for e in result.get("evaluations", []):
                    st.session_state["evaluations"][e["answer_id"]] = e
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
        _render_answers_review()
        return

    q = questions[q_index]
    q_type = q["type"]
    question_text = q["question"]

    # Question card
    type_class = "hr" if q_type == "HR" else "tech"
    badge_label = "HR" if q_type == "HR" else "Technical"
    st.markdown(
        f'<div class="question-card {type_class} animated-element">'
        f'<span class="question-type-badge {type_class}">{badge_label} Question</span>'
        f'<p class="question-text">{question_text}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    answer = st.text_area(
        "Your Answer",
        placeholder="Type your answer here… (aim for 50–150 words for detailed feedback)",
        height=150,
        key=f"answer_{q_index}",
    )

    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("Submit Answer", use_container_width=True):
            if not answer.strip():
                st.warning("Please type an answer before submitting.")
            else:
                with st.spinner("Saving response…"):
                    resp = api_post(
                        "/interview/answer",
                        json_data={
                            "session_id": st.session_state["session_id"],
                            "question": question_text,
                            "answer": answer,
                        },
                    )
                if resp:
                    st.session_state["answers"][q_index] = {
                        "question": question_text,
                        "answer": answer,
                        "answer_id": resp["answer_id"],
                    }
                    st.session_state["q_index"] = q_index + 1
                    st.rerun()
    with c2:
        if st.button("Skip Question", use_container_width=True):
            st.session_state["q_index"] = q_index + 1
            st.rerun()


def _render_answers_review():
    """Show submitted answers with evaluations."""
    st.markdown("---")
    st.markdown('<div class="card-title animated-element"><span class="material-icons-round" style="color:#10B981">assignment_turned_in</span> Interview Performance & Feedback</div>', unsafe_allow_html=True)
    
    for idx, a_data in st.session_state.get("answers", {}).items():
        with st.expander(f"Question {int(idx)+1}: {a_data['question'][:80]}…"):
            st.markdown(f"**Your Answer:**")
            st.markdown(
                f'<p style="font-family:\'Inter\',sans-serif;font-size:0.92rem;color:#334155;background:#F8FAFC;padding:12px 16px;border-radius:10px;border:1px solid #E2E8F0;line-height:1.6;">'
                f'{a_data["answer"]}</p>',
                unsafe_allow_html=True
            )
            
            a_id = a_data.get("answer_id")
            if a_id and a_id in st.session_state.get("evaluations", {}):
                ev = st.session_state["evaluations"][a_id]
                score = ev.get("score", 0)
                color_class = score_color_class(score)
                
                st.markdown(
                    f'<div class="feedback-box">'
                    f'<div class="feedback-header success">'
                    f'<span class="material-icons-round" style="font-size:18px; color: #10B981;">analytics</span>'
                    f'AI Evaluation Score: <span class="{color_class}" style="font-size:1.1rem;margin-left:4px;">{score}/100</span>'
                    f'</div>'
                    f'<p style="margin:8px 0 0;font-size:0.9rem;color:#065F46;line-height:1.5;">{ev.get("feedback", "")}</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                
                suggestions = ev.get("suggestions", [])
                if suggestions:
                    st.markdown(
                        f'<div class="suggestion-box">'
                        f'<div class="feedback-header warning">'
                        f'<span class="material-icons-round" style="font-size:18px; color: #F59E0B;">tips_and_updates</span>'
                        f'Key Improvement Suggestions'
                        f'</div>'
                        f'<ul style="margin:8px 0 0;padding-left:20px;font-size:0.88rem;color:#7C2D12;line-height:1.6;">'
                        + "".join(f"<li>{s}</li>" for s in suggestions)
                        + "</ul></div>",
                        unsafe_allow_html=True,
                    )


# ─── Page: Speech Analysis ────────────────────────────────────────────────────

def page_speech():
    render_header("Speech Analysis", "Upload an audio recording of your interview answer for AI-powered feedback.")

    col1, col2 = st.columns([1, 1.2])

    with col1:
        st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
        st.markdown(
            '<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">mic</span> Upload Speech Audio</div>',
            unsafe_allow_html=True,
        )
        
        # Drag and drop look for audio file upload
        if "speech_result" not in st.session_state:
            st.markdown(
                """
                <div class="upload-box" style="margin-bottom: 20px;">
                    <div class="upload-icon"><span class="material-icons-round" style="font-size: 40px; color: #8B5CF6;">volume_up</span></div>
                    <div style="font-weight: 600; font-size: 0.95rem; color: #0F172A; margin-bottom: 4px;">Upload your answer recording</div>
                    <div style="font-size: 0.8rem; color: #64748B;">wav, mp3, m4a, ogg, or flac (Max 50MB)</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        audio_file = st.file_uploader(
            "Upload audio (wav, mp3, m4a, ogg, flac)",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            label_visibility="collapsed",
        )

        session_id = st.session_state.get("session_id")
        if session_id:
            st.markdown(
                f"""
                <div style="margin: 10px 0; font-size: 0.8rem; color: #8B5CF6; font-weight: 500; display:flex; align-items:center; gap:4px;">
                    <span class="material-icons-round" style="font-size: 16px;">link</span>
                    Linking analysis to current session #{session_id}
                </div>
                """,
                unsafe_allow_html=True
            )

        if audio_file:
            st.audio(audio_file)
            if st.button("Analyse Speech", use_container_width=True):
                with st.spinner("Transcribing audio and assessing delivery…"):
                    result = api_post(
                        "/speech/analyse",
                        files={"file": (audio_file.name, audio_file.getvalue(), "audio/*")},
                        data={"session_id": session_id} if session_id else None,
                    )
                if result:
                    st.session_state["speech_result"] = result
                    st.toast("Speech analyzed successfully!")
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        if "speech_result" in st.session_state:
            r = st.session_state["speech_result"]

            # Confidence gauge
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title"><span class="material-icons-round" style="color:#14B8A6">offline_bolt</span> Delivery Confidence</div>',
                unsafe_allow_html=True,
            )
            conf = r["confidence_score"]
            color_gauge = "#10B981" if conf >= 70 else ("#F59E0B" if conf >= 40 else "#EF4444")
            st.markdown(render_circular_progress(conf, "Confidence", size=140, color=color_gauge), unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            # Transcript
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">description</span> Transcribed Speech</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                f'<p style="font-family:\'JetBrains Mono\',monospace;font-size:0.9rem;'
                f'background:#F8FAFC;padding:18px 20px;border-radius:12px;line-height:1.7;'
                f'border:1px solid #E2E8F0;color:#334155;margin-bottom:12px;">'
                f'“{r["transcript"] or "No speech detected."}”</p>',
                unsafe_allow_html=True,
            )
            
            # Sub-metrics under transcript
            col_t1, col_t2 = st.columns(2)
            with col_t1:
                st.markdown(
                    f'<div style="background:#F1F5F9;border-radius:10px;padding:10px 14px;text-align:center;">'
                    f'<div style="font-size:0.75rem;color:#64748B;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;">Word Count</div>'
                    f'<div style="font-size:1.25rem;color:#0F172A;font-weight:700;margin-top:2px;">{r["word_count"]}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with col_t2:
                # Calculate filler percentage
                fillers = r.get("filler_words", {})
                total_fillers = sum(fillers.values())
                filler_pct = (total_fillers / max(r['word_count'], 1)) * 100
                st.markdown(
                    f'<div style="background:#F1F5F9;border-radius:10px;padding:10px 14px;text-align:center;">'
                    f'<div style="font-size:0.75rem;color:#64748B;font-weight:600;text-transform:uppercase;letter-spacing:0.5px;">Filler Ratio</div>'
                    f'<div style="font-size:1.25rem;color:#{ "EF4444" if filler_pct > 5 else "10B981" };font-weight:700;margin-top:2px;">{filler_pct:.1f}%</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            st.markdown("</div>", unsafe_allow_html=True)

            # Filler word chart
            fillers = r.get("filler_words", {})
            if fillers:
                st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
                st.markdown(
                    '<div class="card-title"><span class="material-icons-round" style="color:#F87171">bar_chart</span> Filler Word Frequency</div>',
                    unsafe_allow_html=True,
                )
                fig = px.bar(
                    x=list(fillers.keys()),
                    y=list(fillers.values()),
                    labels={"x": "Word", "y": "Count"},
                    color=list(fillers.values()),
                    color_continuous_scale=["#38BDF8", "#F87171"],
                )
                fig.update_layout(
                    height=240,
                    margin=dict(t=15, b=15, l=15, r=15),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    coloraxis_showscale=False,
                    font_family="Inter",
                    font_color="#475569",
                    xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11, family="Poppins")),
                    yaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=11)),
                )
                st.plotly_chart(fig, use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)
            else:
                st.success("🎉 No filler words detected — excellent speech delivery!")
        else:
            st.markdown(
                '<div class="dashboard-card animated-element" style="text-align:center;color:#94A3B8;padding:48px 24px;">'
                '<span class="material-icons-round" style="font-size:3.5rem;color:#CBD5E1;margin-bottom:12px;">record_voice_over</span>'
                '<p style="color:#64748B;font-weight:500;font-size:0.95rem;">Upload an audio recording to trigger speech clarity, delivery, and pacing analysis.</p>'
                '</div>',
                unsafe_allow_html=True,
            )


# ─── Page: Dashboard ─────────────────────────────────────────────────────────

def page_dashboard():
    render_header("Analytics Dashboard", "View aggregate performance metrics, AI scores, and skill matching history.")

    data = api_get("/dashboard/summary")
    if not data:
        st.warning("Could not load dashboard data. Make sure the database is initialized.")
        return

    # ── Top metrics ───────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    
    with c1:
        st.markdown(
            f'<div class="metric-card blue animated-element">'
            f'<div class="metric-value">{data.get("total_resumes", 0)}</div>'
            f'<div class="metric-label">Resumes Analyzed</div></div>',
            unsafe_allow_html=True
        )
    with c2:
        st.markdown(
            f'<div class="metric-card violet animated-element">'
            f'<div class="metric-value">{data.get("total_sessions", 0)}</div>'
            f'<div class="metric-label">Sessions Started</div></div>',
            unsafe_allow_html=True
        )
    with c3:
        avg_score = data.get("average_interview_score", 0)
        st.markdown(
            f'<div class="metric-card teal animated-element">'
            f'<div class="metric-value">{avg_score:.1f}%</div>'
            f'<div class="metric-label">Avg AI Score</div></div>',
            unsafe_allow_html=True
        )
    with c4:
        speech_count = len(data.get("speech_analyses", []))
        st.markdown(
            f'<div class="metric-card coral animated-element">'
            f'<div class="metric-value">{speech_count}</div>'
            f'<div class="metric-label">Voice Uploads</div></div>',
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Score trend chart ─────────────────────────────────────
    evals = data.get("evaluations", [])
    if evals:
        st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
        st.markdown('<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">trending_up</span> Interview Score Trend</div>', unsafe_allow_html=True)

        scores = [e["score"] for e in evals]
        labels = [f"Q{i+1}" for i in range(len(scores))]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=labels, y=scores,
            mode="lines+markers",
            line=dict(color="#8B5CF6", width=3),
            marker=dict(size=8, color="#FFFFFF", line=dict(color="#8B5CF6", width=2.5)),
            fill="tozeroy",
            fillcolor="rgba(139, 92, 246, 0.05)",
            name="Score",
        ))
        fig.add_hline(y=60, line_dash="dot", line_color="#14B8A6", annotation_text="Good threshold")
        fig.add_hline(y=80, line_dash="dot", line_color="#8B5CF6", annotation_text="Excellent threshold")
        fig.update_layout(
            height=280,
            margin=dict(t=20, b=20, l=20, r=20),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_family="Inter",
            font_color="#475569",
            yaxis=dict(range=[0, 105], gridcolor="#F1F5F9", tickfont=dict(size=11)),
            xaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=11)),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    # ── Skill gap chart ───────────────────────────────────────
    with col1:
        gaps = data.get("skill_gaps", [])
        if gaps:
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown('<div class="card-title"><span class="material-icons-round" style="color:#38BDF8">leaderboard</span> Skill Gap Analysis History</div>', unsafe_allow_html=True)
            roles = [g["job_role"] for g in gaps[-8:]]
            scores_g = [g["match_score"] for g in gaps[-8:]]
            fig3 = go.Figure(go.Bar(
                x=scores_g, y=roles,
                orientation="h",
                marker=dict(
                    color=scores_g,
                    colorscale=[[0, "#FCA5A5"], [0.5, "#FED7AA"], [1, "#A7F3D0"]],
                    cmin=0, cmax=100,
                ),
                text=[f"{s}%" for s in scores_g],
                textposition="inside",
                textfont=dict(color="#0F172A", family="Inter", size=11, weight="bold"),
            ))
            fig3.update_layout(
                height=260,
                margin=dict(t=15, b=15, l=15, r=15),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_family="Inter",
                font_color="#475569",
                xaxis=dict(range=[0, 105], gridcolor="#F1F5F9", tickfont=dict(size=11)),
                yaxis=dict(tickfont=dict(size=11, family="Poppins")),
                showlegend=False,
            )
            st.plotly_chart(fig3, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("No skill gap analyses recorded yet.")

    # ── Speech confidence chart ───────────────────────────────
    with col2:
        speech_rows = data.get("speech_analyses", [])
        if speech_rows:
            st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
            st.markdown('<div class="card-title"><span class="material-icons-round" style="color:#14B8A6">history</span> Speech Confidence History</div>', unsafe_allow_html=True)
            conf_scores = [s["confidence_score"] for s in speech_rows[-10:]]
            labels = [f"Voice {i+1}" for i in range(len(conf_scores))]
            fig4 = px.line(
                x=labels, y=conf_scores,
                markers=True,
            )
            fig4.update_traces(
                line=dict(color="#14B8A6", width=3),
                marker=dict(size=8, color="#FFFFFF", line=dict(color="#14B8A6", width=2.5))
            )
            fig4.update_layout(
                height=260,
                margin=dict(t=15, b=15, l=15, r=15),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_family="Inter",
                font_color="#475569",
                yaxis=dict(range=[0, 105], gridcolor="#F1F5F9", tickfont=dict(size=11)),
                xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11)),
                showlegend=False,
            )
            st.plotly_chart(fig4, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("No speech analyses recorded yet.")

    # ── Score distribution ────────────────────────────────────
    if evals:
        st.markdown('<div class="dashboard-card animated-element">', unsafe_allow_html=True)
        st.markdown('<div class="card-title"><span class="material-icons-round" style="color:#8B5CF6">insert_chart</span> Score Distribution</div>', unsafe_allow_html=True)
        fig5 = px.histogram(
            x=[e["score"] for e in evals],
            nbins=10,
            color_discrete_sequence=["#8B5CF6"],
            labels={"x": "Score Range", "y": "Frequency"},
        )
        fig5.update_traces(
            marker=dict(line=dict(color="#FFFFFF", width=1.5)),
        )
        fig5.update_layout(
            height=240,
            margin=dict(t=15, b=15, l=15, r=15),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            bargap=0.15,
            font_family="Inter",
            font_color="#475569",
            xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=11)),
            yaxis=dict(gridcolor="#F1F5F9", tickfont=dict(size=11)),
            showlegend=False,
        )
        st.plotly_chart(fig5, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ─── Sidebar Navigation ───────────────────────────────────────────────────────

def sidebar():
    st.sidebar.markdown(
        """
        <div style="padding: 24px 16px 16px;">
            <div style="display: flex; align-items: center; gap: 10px;">
                <div style="background: linear-gradient(135deg, #8B5CF6 0%, #38BDF8 100%); 
                            width: 38px; height: 38px; border-radius: 10px; 
                            display: flex; align-items: center; justify-content: center; 
                            box-shadow: 0 4px 12px rgba(139, 92, 246, 0.3);">
                    <span class="material-icons-round" style="color: white !important; font-size: 22px;">psychology</span>
                </div>
                <div>
                    <div style="font-family: 'Poppins', sans-serif; font-size: 1.35rem; font-weight: 700; letter-spacing: -0.5px; color: #0F172A !important; line-height: 1.2;">
                        Prep<span style="color: #8B5CF6 !important;">AI</span>
                    </div>
                    <div style="font-size: 0.72rem; font-weight: 600; color: #64748B !important; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 2px;">
                        AI Coach
                    </div>
                </div>
            </div>
        </div>
        <hr style="border-color: #E2E8F0; margin: 12px 16px 20px;">
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        ["📄 Resume Analyser", "🎯 Skill Gap", "🎤 Interview Simulator", "🎙️ Speech Analysis", "📊 Dashboard"],
        label_visibility="collapsed",
    )

    st.sidebar.markdown("<br>", unsafe_allow_html=True)

    # Status indicators
    if "resume_id" in st.session_state:
        st.sidebar.markdown(
            f'<div style="background:rgba(16,185,129,0.08);border-radius:10px;border:1px solid rgba(16,185,129,0.15);padding:12px 16px;margin:8px 16px;">'
            f'<div style="display:flex;align-items:center;gap:8px;">'
            f'<span class="material-icons-round" style="color:#10B981 !important;font-size:18px;">check_circle</span>'
            f'<span style="color:#065F46 !important;font-size:0.78rem;font-weight:600;">Resume Loaded (ID #{st.session_state["resume_id"]})</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
    if "session_id" in st.session_state:
        st.sidebar.markdown(
            f'<div style="background:rgba(139,92,246,0.08);border-radius:10px;border:1px solid rgba(139,92,246,0.15);padding:12px 16px;margin:8px 16px;">'
            f'<div style="display:flex;align-items:center;gap:8px;">'
            f'<span class="material-icons-round" style="color:#8B5CF6 !important;font-size:18px;">videocam</span>'
            f'<span style="color:#5B21B6 !important;font-size:0.78rem;font-weight:600;">Session #{st.session_state["session_id"]} Active</span>'
            f'</div></div>',
            unsafe_allow_html=True,
        )

    st.sidebar.markdown(
        """<hr style="border-color:#E2E8F0;margin:16px;">
        <div style="font-size:0.72rem;color:#94A3B8 !important;text-align:center;padding-bottom:12px;">
        PrepAI v1.1 · FastAPI + Streamlit
        </div>""",
        unsafe_allow_html=True,
    )
    return page


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    page = sidebar()

    if page == "📄 Resume Analyser":
        page_resume()
    elif page == "🎯 Skill Gap":
        page_skill_gap()
    elif page == "🎤 Interview Simulator":
        page_interview()
    elif page == "🎙️ Speech Analysis":
        page_speech()
    elif page == "📊 Dashboard":
        page_dashboard()


if __name__ == "__main__":
    main()
