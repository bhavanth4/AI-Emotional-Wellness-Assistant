"""
voice.py — Microphone recording module
Records audio and saves as voice.wav
"""

import sounddevice as sd
from scipy.io.wavfile import write
import numpy as np

SAMPLE_RATE = 44100
OUTPUT_FILE  = "voice.wav"


def record_audio(duration: int = 5, sample_rate: int = SAMPLE_RATE, filename: str = OUTPUT_FILE) -> str:
    """
    Records audio from the default microphone.
    Returns path to saved WAV file.
    """
    try:
        audio_data = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype="int16"
        )
        sd.wait()

        if np.max(np.abs(audio_data)) < 100:
            raise RuntimeError("Audio appears silent. Check your microphone and try again.")

        write(filename, sample_rate, audio_data)
        return filename

    except sd.PortAudioError as e:
        raise RuntimeError(f"Microphone error: {e}")
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"Recording failed: {e}")
