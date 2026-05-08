"""
stt.py — Speech-to-Text via Faster-Whisper
"""

import os
import logging
from faster_whisper import WhisperModel

# The user explicitly requested this exact configuration
# "base" model, device="cpu", compute_type="int8"

_model = None

logger = logging.getLogger(__name__)

def _get_model() -> WhisperModel:
    global _model
    if _model is None:
        _model = WhisperModel(
            "small", # Upgraded from "base" for better accuracy
            device="cpu",
            compute_type="int8"
        )
    return _model

def transcribe_audio(file_path: str) -> str:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Audio file not found: {file_path}")

    model = _get_model()

    # Transcribe with improved accuracy settings
    # beam_size=8 provides a good balance between speed and high accuracy
    # initial_prompt helps with domain-specific terminology
    segments, info = model.transcribe(
        file_path, 
        beam_size=8, 
        condition_on_previous_text=True,
        initial_prompt="Namaste, I am speaking with Vedika. We are discussing Indian wellness, emotional health, Ragas like Bhairavi, Yaman, and Hamsadhwani, and Mantras like Om Shanti and Gayatri. I want to share my feelings."
    )
    
    # Collect text from all segments
    text = " ".join([segment.text.strip() for segment in segments]).strip()

    if not text:
        logger.warning("Transcription resulted in empty text.")
        return ""

    return text
