"""
audio_noise_reduction.py — Advanced Audio Pre-processing
Implements spectral gating for noise reduction, peak normalization, 
and silence trimming to improve Speech-to-Text accuracy.
"""

import os
import numpy as np
import scipy.io.wavfile as wav
import noisereduce as nr
from scipy.io import wavfile
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AudioProcessor")

class AudioProcessor:
    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        logger.info("AudioProcessor initialized for noise reduction and normalization.")

    def process_audio(self, input_path: str, output_path: str = "processed_voice.wav", 
                      do_noise_reduction: bool = True) -> str:
        """
        Full pipeline: Noise Reduction -> Normalization -> Silence Trimming
        
        Args:
            input_path (str): Path to raw WAV file.
            output_path (str): Path to save processed WAV.
            do_noise_reduction (bool): Toggle for noise reduction.
            
        Returns:
            str: Path to the processed file.
        """
        if not os.path.exists(input_path):
            logger.error(f"Input file not found: {input_path}")
            return input_path

        try:
            # 1. Load Audio
            rate, data = wavfile.read(input_path)
            
            # Handle stereo to mono conversion if necessary
            if len(data.shape) > 1:
                data = np.mean(data, axis=1)
                
            # Convert to float32 for high-precision processing
            audio_float = data.astype(np.float32)

            # 2. Noise Reduction (using stationary noise assumption for low latency)
            if do_noise_reduction:
                # prop_decrease=0.8 is a good balance to avoid "underwater" artifacts
                audio_float = nr.reduce_noise(
                    y=audio_float, 
                    sr=rate, 
                    stationary=True,
                    prop_decrease=0.8
                )

            # 3. Peak Normalization
            # Ensures audio is at consistent volume before STT
            max_val = np.max(np.abs(audio_float))
            if max_val > 0:
                audio_float = audio_float / max_val

            # 4. Silence Trimming
            # Remove leading/trailing silence to reduce STT compute time
            trimmed_audio = self._trim_silence(audio_float)

            # 5. Convert back to int16 for WAV compatibility
            final_audio = (trimmed_audio * 32767).astype(np.int16)

            # 6. Save File
            wavfile.write(output_path, rate, final_audio)
            
            logger.info(f"Audio processing complete. Noise Reduction: {'ON' if do_noise_reduction else 'OFF'}")
            return output_path

        except Exception as e:
            logger.error(f"Critical error in audio processing pipeline: {e}")
            return input_path

    def _trim_silence(self, audio: np.ndarray, threshold: float = 0.05) -> np.ndarray:
        """
        Basic silence trimming using an amplitude threshold.
        """
        mask = np.abs(audio) > threshold
        if not np.any(mask):
            return audio # Entirely silent, return as is
            
        start_idx = np.argmax(mask)
        end_idx = len(mask) - np.argmax(mask[::-1])
        
        # Add small padding (0.1s) back if possible to avoid abrupt cuts
        padding = int(0.1 * self.sample_rate)
        start_idx = max(0, start_idx - padding)
        end_idx = min(len(audio), end_idx + padding)
        
        return audio[start_idx:end_idx]

# Singleton instance
processor = AudioProcessor()

def apply_noise_reduction(input_file: str, do_reduce: bool = True) -> str:
    """Convenience wrapper for the application."""
    return processor.process_audio(input_file, "processed_voice.wav", do_reduce)

if __name__ == "__main__":
    # Simple test (requires a voice.wav to exist)
    if os.path.exists("voice.wav"):
        res = apply_noise_reduction("voice.wav", do_reduce=True)
        print(f"Test complete. Output: {res}")
    else:
        print("Please record a voice.wav first to test.")
