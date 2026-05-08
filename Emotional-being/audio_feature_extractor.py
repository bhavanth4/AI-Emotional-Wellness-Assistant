"""
audio_feature_extractor.py — Acoustic Feature Extraction
Uses Librosa to extract MFCCs, pitch, energy, tempo, and spectral features.
Provides heuristic analysis for voice emotion detection.
"""

import librosa
import numpy as np
import logging
import os
import scipy.io.wavfile as wavfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FeatureExtractor")

class AudioFeatureExtractor:
    def __init__(self, sample_rate=22050):
        self.sample_rate = sample_rate
        logger.info(f"AudioFeatureExtractor initialized at {sample_rate}Hz.")

    def extract_features(self, file_path: str) -> dict:
        """
        Extracts key acoustic features from a WAV file.
        
        Returns:
            dict: {mfcc, pitch, energy, tempo, spectral_centroid, spectral_bandwidth, spectral_contrast}
        """
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return {}

        try:
            # 1. Load Audio
            # We try multiple ways to load the file, as Windows environments can have 
            # issues with specific backend libraries like soundfile or ffmpeg.
            y = None
            sr = None
            
            try:
                # Method A: Librosa native (uses soundfile/audioread)
                y, sr = librosa.load(file_path, sr=self.sample_rate)
            except Exception as e1:
                logger.warning(f"Librosa load failed: {e1}. Trying Scipy fallback...")
                try:
                    # Method B: Scipy fallback (faster for standard WAV)
                    native_sr, data = wavfile.read(file_path)
                    # Convert to float and normalize
                    y = data.astype(np.float32)
                    if np.max(np.abs(y)) > 1.0:
                        y = y / 32768.0
                    if len(y.shape) > 1:
                        y = np.mean(y, axis=1)
                    sr = native_sr
                except Exception as e2:
                    logger.error(f"All loading methods failed. A: {e1}, B: {e2}")
                    return {}
            
            if y is None or len(y) == 0:
                logger.warning("Audio data is empty or null.")
                return {}

            # 2. MFCC (Mel-frequency cepstral coefficients)
            # Captures the 'texture' of the sound
            mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
            mfcc_summary = np.mean(mfccs, axis=1)

            # 3. Pitch Tracking
            pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
            # Find the strongest pitches
            pitch_values = pitches[pitches > 0]
            avg_pitch = np.mean(pitch_values) if len(pitch_values) > 0 else 0

            # 4. Energy (Root Mean Square)
            # Corresponds to perceived loudness/intensity
            rms = librosa.feature.rms(y=y)
            avg_energy = np.mean(rms)

            # 5. Tempo (Beats Per Minute)
            # Measures the rhythm/speed of speech
            tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
            # librosa returns tempo as a 1D array in newer versions or a float in older ones
            if isinstance(tempo, np.ndarray):
                tempo = tempo[0]

            # 6. Spectral Features
            # Spectral Centroid: 'brightness' of sound
            # Spectral Bandwidth: 'range' of frequencies
            spec_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
            spec_bandwidth = np.mean(librosa.feature.spectral_bandwidth(y=y, sr=sr))
            spec_contrast = np.mean(librosa.feature.spectral_contrast(y=y, sr=sr))

            features = {
                "mfcc": mfcc_summary.tolist(),
                "pitch": round(float(avg_pitch), 2),
                "energy": round(float(avg_energy), 4),
                "tempo": round(float(tempo), 1),
                "spectral_centroid": round(float(spec_centroid), 2),
                "spectral_bandwidth": round(float(spec_bandwidth), 2),
                "spectral_contrast": round(float(spec_contrast), 2)
            }
            
            logger.info(f"Extracted features for {os.path.basename(file_path)}: Pitch={features['pitch']}Hz, Energy={features['energy']}")
            return features

        except Exception as e:
            logger.error(f"Error during feature extraction: {e}")
            return {}

    def get_voice_tone_summary(self, features: dict) -> dict:
        """
        Provides a human-readable interpretation of the voice features.
        """
        if not features:
            return {"tone": "unknown", "intensity": "none"}

        energy = features.get("energy", 0)
        pitch = features.get("pitch", 0)
        tempo = features.get("tempo", 0)

        # Baseline heuristics (simplified for production logic)
        # Intensity: High energy usually means high arousal (excitement, anger, panic)
        if energy > 0.06:
            intensity = "high"
        elif energy > 0.02:
            intensity = "moderate"
        else:
            intensity = "low"

        # Tone: Combination of pitch and tempo
        if pitch > 220 and tempo > 120:
            tone = "elevated/stressed"
        elif pitch < 150 and energy < 0.02:
            tone = "subdued/sad"
        elif pitch > 180 and energy > 0.04:
            tone = "energetic/happy"
        else:
            tone = "stable/neutral"

        return {
            "tone": tone,
            "intensity": intensity,
            "pitch_label": f"{pitch} Hz",
            "tempo_label": f"{tempo} BPM"
        }

# Singleton instance
extractor = AudioFeatureExtractor()

def analyze_audio_features(file_path: str) -> dict:
    """Convenience wrapper for the application."""
    features = extractor.extract_features(file_path)
    tone_data = extractor.get_voice_tone_summary(features)
    return {
        "features": features,
        "analysis": tone_data
    }

if __name__ == "__main__":
    # Test
    test_file = "voice.wav"
    if os.path.exists(test_file):
        result = analyze_audio_features(test_file)
        print(result["analysis"])
    else:
        print("voice.wav not found.")
