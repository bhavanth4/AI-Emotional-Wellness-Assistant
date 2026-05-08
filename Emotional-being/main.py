"""
main.py — Vedika AI FastAPI Backend
Centralized service for transcription, emotion analysis, and memory management.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import shutil
import os
import uvicorn
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR / ".env.local")

# Import existing core logic
from stt import transcribe_audio
from voice_agent import analyze_emotion_from_text, agent_respond_stream
from audio_noise_reduction import apply_noise_reduction
from audio_feature_extractor import analyze_audio_features
from memory_manager import save_turn, memory

app = FastAPI(title="Vedika AI Backend", version="1.0.0")

# Enable CORS for Streamlit
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Data Models ─────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    history: List[dict]
    message: str

class AnalysisRequest(BaseModel):
    text: str
    voice_features: Optional[dict] = None

class MemorySaveRequest(BaseModel):
    user_text: str
    assistant_text: str
    emotion_data: dict

# ── Routes ──────────────────────────────────────────────────────────────────

@app.post("/transcribe")
async def transcribe(file: UploadFile = File(...), noise_reduce: bool = True):
    """Handles audio upload, optional noise reduction, and transcription."""
    temp_path = f"upload_{file.filename}"
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 1. Noise Reduction
        process_path = temp_path
        if noise_reduce:
            process_path = apply_noise_reduction(temp_path, do_reduce=True)
            
        # 2. Feature Extraction (Acoustic)
        voice_features = analyze_audio_features(process_path)
        
        # 3. Transcription
        transcript = transcribe_audio(process_path)
        
        return {
            "transcript": transcript,
            "voice_features": voice_features,
            "status": "success" if transcript else "empty_speech"
        }
    except Exception as e:
        import logging
        logger = logging.getLogger("FastAPI")
        logger.error(f"Transcribe error: {e}")
        # Return a 200 with error info instead of 500 for better client handling
        return {
            "transcript": "",
            "voice_features": {},
            "status": "error",
            "error": str(e)
        }
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        if os.path.exists("processed_voice.wav"):
            os.remove("processed_voice.wav")

@app.post("/analyze-emotion")
async def analyze_emotion(request: AnalysisRequest):
    """Analyzes emotion from text and acoustic features."""
    try:
        result = analyze_emotion_from_text(request.text, request.voice_features)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streams token-by-token response from Vedika."""
    try:
        # We wrap the generator in a StreamingResponse
        return StreamingResponse(
            agent_respond_stream(request.history, request.message),
            media_type="text/plain"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/memory/trends")
async def get_trends():
    """Retrieves emotional trends from history."""
    return memory.get_mood_trends()

@app.post("/memory/save")
async def save_interaction(request: MemorySaveRequest):
    """Saves a completed turn to persistent memory."""
    try:
        save_turn(request.user_text, request.assistant_text, request.emotion_data)
        return {"status": "saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/greet")
async def greet():
    """Returns the initial warm greeting from Vedika."""
    from voice_agent import agent_greet
    return {"greeting": agent_greet()}

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
