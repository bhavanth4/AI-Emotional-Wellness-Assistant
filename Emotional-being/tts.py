"""
tts.py — Text-to-Speech via edge-tts (threaded)
"""

import threading
import asyncio
import tempfile
import os

# Hide pygame support prompt
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import edge_tts

_tts_lock = threading.Lock()
_stop_flag = threading.Event()

def stop_speaking():
    """Stop any currently playing TTS and signal threads to abort."""
    _stop_flag.set()
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
    except Exception:
        pass

def speak_text(text: str, emotion: str = "neutral") -> None:
    """Entry point for speaking text with emotion awareness."""
    from voice_engine import speak_with_emotion
    speak_with_emotion(text, emotion)

# Internal helper for sentence-based streaming if needed
def speak_text_direct(text: str, emotion: str = "neutral") -> None:
    """Original edge-tts logic for cases where direct fallback is needed."""
    def _speak():
        voice = "en-IN-NeerjaNeural"
        
        # Adjust rate and pitch based on emotion for more 'accurate' emotional tone
        # Default baseline
        rate = "+5%"
        pitch = "+0Hz"
        
        emo_lower = emotion.lower()
        print(f"[TTS DEBUG] Using Emotion: {emo_lower}")
        if "sad" in emo_lower:
            rate = "-20%"   # Much slower, somber
            pitch = "-5Hz"  # Deeper, heavy tone
        elif "anxiety" in emo_lower or "fear" in emo_lower:
            rate = "-15%"   # Slower, cautious
            pitch = "-2Hz"  # Slightly lower, steady
        elif "happy" in emo_lower or "joy" in emo_lower:
            rate = "+25%"   # Very energetic and bright
            pitch = "+8Hz"  # Higher, cheerful tone
        elif "angry" in emo_lower:
            rate = "+5%"    # Deliberate, forceful
            pitch = "-8Hz"  # Very low, grounded and serious
        elif "stress" in emo_lower:
            rate = "-10%"   # Calming, meditative
            pitch = "0Hz"   # Neutral but slow
            
        async def _generate_and_play():
            _stop_flag.clear()
            with _tts_lock:
                path = None
                try:
                    if _stop_flag.is_set(): return

                    fd, path = tempfile.mkstemp(suffix=".mp3")
                    os.close(fd)
                    
                    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
                    await communicate.save(path)
                    
                    if _stop_flag.is_set(): return

                    pygame.mixer.init()
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.play()
                    
                    while pygame.mixer.music.get_busy():
                        if _stop_flag.is_set():
                            pygame.mixer.music.stop()
                            break
                        await asyncio.sleep(0.05)
                        
                except Exception as e:
                    print(f"[TTS] {e}")
                finally:
                    if path and os.path.exists(path):
                        try:
                            os.remove(path)
                        except Exception:
                            pass
                
        asyncio.run(_generate_and_play())

    t = threading.Thread(target=_speak, daemon=True)
    t.start()
    # Removing t.join() to make the speech completely non-blocking
