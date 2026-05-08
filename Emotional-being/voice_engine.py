"""
voice_engine.py — Emotional AI Voice Engine
Uses Google Cloud Text-to-Speech with SSML for emotion-based modulation.
Includes fallback to edge-tts for robust production use.
"""

import os
import threading
import tempfile
import logging
import pygame
from google.cloud import texttospeech
import asyncio
from tts import _stop_flag

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VoiceEngine")

class VoiceEngine:
    def __init__(self):
        self.client = None
        self._init_client()
        self.voice_lock = threading.Lock()

    def _init_client(self):
        try:
            # Check for GOOGLE_APPLICATION_CREDENTIALS
            if os.getenv("GOOGLE_APPLICATION_CREDENTIALS") or os.getenv("GOOGLE_API_KEY"):
                self.client = texttospeech.TextToSpeechClient()
                logger.info("Google Cloud TTS Client initialized successfully.")
            else:
                logger.warning("Google credentials not found. Will use edge-tts fallback.")
        except Exception as e:
            logger.error(f"Failed to initialize Google TTS: {e}")

    def _build_ssml(self, text: str, emotion: str) -> str:
        """Constructs SSML with emotional prosody."""
        emo = emotion.lower()
        
        # Default settings (Neutral)
        pitch = "0pt"
        rate = "1.0"
        volume = "0dB"
        emphasis = "moderate"
        
        if "sad" in emo:
            pitch = "-5st"  # Significantly lower
            rate = "0.75"   # Very slow and somber
            volume = "-4dB" 
            emphasis = "reduced"
        elif "joy" in emo or "happy" in emo:
            pitch = "+4st"   # Bright and high
            rate = "1.3"    # Fast and energetic
            volume = "+4dB" 
            emphasis = "strong"
        elif "anxiety" in emo or "fear" in emo:
            pitch = "-2st"   # Reassuringly deep
            rate = "0.85"   # Slow and steady
            volume = "-1dB"
            emphasis = "moderate"
        elif "angry" in emo:
            pitch = "-6st"   # Very low and grounded
            rate = "0.75"   # Slow and deliberate
            volume = "+5dB" # Loud and impactful
            emphasis = "strong"
        elif "stress" in emo:
            pitch = "0pt"
            rate = "0.8"    # Very meditative rhythm
            volume = "-2dB"
            emphasis = "moderate"

        # SSML Template
        ssml = f"""
        <speak>
            <prosody pitch="{pitch}" rate="{rate}" volume="{volume}">
                <emphasis level="{emphasis}">
                    {text}
                </emphasis>
            </prosody>
        </speak>
        """
        return ssml

    def speak(self, text: str, emotion: str = "neutral"):
        """Main entry point for speech generation with fallback."""
        if self.client:
            try:
                self._speak_google(text, emotion)
                return
            except Exception as e:
                logger.error(f"Google TTS failed: {e}. Falling back...")
        
        # Fallback to edge-tts
        from tts import speak_text_direct as edge_speak
        edge_speak(text, emotion)

    def _speak_google(self, text: str, emotion: str):
        def _task():
            try:
                with self.voice_lock:
                    synthesis_input = texttospeech.SynthesisInput(ssml=self._build_ssml(text, emotion))
                    
                    # Note: We use an Indian English voice for Vedika
                    voice = texttospeech.VoiceSelectionParams(
                        language_code="en-IN",
                        name="en-IN-Wavenet-D", # Premium Wavenet voice
                        ssml_gender=texttospeech.SsmlVoiceGender.FEMALE
                    )
                    
                    audio_config = texttospeech.AudioConfig(
                        audio_encoding=texttospeech.AudioEncoding.MP3
                    )

                    response = self.client.synthesize_speech(
                        input=synthesis_input, voice=voice, audio_config=audio_config
                    )

                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as temp_file:
                        temp_file.write(response.audio_content)
                        temp_path = temp_file.name

                    if _stop_flag.is_set(): return
                    self._play_audio(temp_path)
            except Exception as e:
                logger.error(f"Google Synthesis Error: {e}")
                # Secondary fallback if synthesis itself fails
                from tts import speak_text_direct as edge_speak
                edge_speak(text, emotion)

        threading.Thread(target=_task, daemon=True).start()

    def _play_audio(self, path: str):
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                if _stop_flag.is_set():
                    pygame.mixer.music.stop()
                    break
                pygame.time.Clock().tick(10)
            pygame.mixer.music.unload()
        finally:
            if os.path.exists(path):
                os.remove(path)

# Singleton
engine = VoiceEngine()

def speak_with_emotion(text, emotion="neutral"):
    engine.speak(text, emotion)
