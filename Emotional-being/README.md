# 🕉️ Vedika — Indian AI Emotional Wellness Assistant

A real-time Indian wellness voice assistant with:
- **Interactive voice agent** (talk with Vedika, your Indian wellness guide)
- **Quick analysis mode** (record → emotion → Indian therapeutic prescription)
- **18 Indian healing audio tracks** generated locally (no internet needed for audio)
- **Full Indian audio library**: Mantras · Nature · Classical Ragas · Chakra Frequencies

---

## 📁 Project Structure

```
ai_wellness_v2/
├── app.py            ← Main Streamlit UI (two modes)
├── voice.py          ← Microphone recording
├── stt.py            ← Faster-Whisper local speech-to-text
├── voice_agent.py    ← Vedika conversational agent + emotion detection
├── tts.py            ← Text-to-speech (edge-tts neural voice)
├── indian_audio.py   ← Full Indian audio catalog + numpy generators
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Python 3.9+, create virtualenv

```bash
python -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

**Linux extras:**
```bash
sudo apt-get install python3-pyaudio portaudio19-dev espeak
```

**macOS extras:**
```bash
brew install portaudio
```

### 3. Set Groq API key

**Recommended (works across restarts): create a `.env` file in project root**
```env
GROQ_API_KEY=your_groq_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="your_groq_api_key_here"
```

**macOS/Linux:**
```bash
export GROQ_API_KEY=your_groq_api_key_here
```

**Persist on Windows (optional):**
```powershell
setx GROQ_API_KEY "your_groq_api_key_here"
```
Get your free key at: https://console.groq.com

### 4. Run

```bash
streamlit run app.py
```

---

## 🎯 Two Modes

### 💬 Talk with Vedika (Voice Agent)
- Click **Begin Session**
- Type or click 🎤 **Speak** (records 5s)
- Vedika responds with Indian wellness wisdom, Vedic philosophy, and therapy
- She detects your emotion in real-time and suggests the perfect Indian healing track
- Click **▶ Play** to hear the track
- Full conversation history maintained per session

### ⚡ Quick Analysis
- Click **Record & Analyse**
- Speaks 5 seconds → Whisper STT → Emotion detection
- Get emotion, mood, therapy message, and prescribed Indian audio
- Full audio library browsable on the right

---

## 🎵 Indian Audio Library (18 Tracks)

### 🕉️ Mantras
| Track | Hz | Good For |
|-------|----|----------|
| Om Chanting | 136.1 Hz | Anxiety, stress |
| Gayatri Mantra | 528 Hz | Mental clarity, stress |
| Mahamrityunjaya Mantra | 396 Hz | Fear, grief, anger |

### 🌿 Nature Sounds
| Track | Good For |
|-------|----------|
| Kerala Monsoon Rain | Anger, stress |
| Himalayan Stream | Focus, calm |
| Indian Village Morning Birds | Sadness, mood lift |
| Temple Bells (Ghanta) | Grounding, anxiety |

### 🎶 Indian Classical (rāga-aware synthesis)
Each classical preset uses a short **āroha–avaroha** loop on a 12-step śruti ladder (simplified digital nāda), with timbre hints for bansuri, veena, or sitar.

| Track | Rāga | Thāṭ / note | Good For |
|-------|------|-------------|----------|
| Bansuri | Bhairavi | Bhairavi (komal re, ga, dha, ni) | Grief, introspection |
| Veena | Hamsadhwani | Shankarabharanam / Bilaval | Mental fatigue, clarity |
| Sitar | Yaman | Kalyan (tīvrā Ma) | Evening peace, warmth |
| Sitar | Darbāri Kāṅḍā | Asāvari | Deep anxiety, late night |
| Bansuri | Bageshri | Kāfi | Melancholy, winding down |
| Veena | Malkauns | Bhairavi (pentatonic komal set) | Anger cooling, focus |
| Tanpura Drone | — | Sa–Pa–Sa | Meditation, anxiety |

### 🔮 Healing Frequencies / Nada Yoga
| Track | Hz | Chakra |
|-------|----|--------|
| Tibetan Singing Bowl | 528 Hz | Heart (Anahata) |
| Root Chakra | 396 Hz | Muladhara |
| Heart Chakra | 639 Hz | Anahata |
| Nada Yoga AUM | 432 Hz | Universal |

---

## 🤖 About Vedika

Vedika is your voice wellness companion who:
- Speaks with the warmth of an elder sister
- Weaves Vedic wisdom with modern emotional support
- Recommends specific Indian healing audio during your session
- Remembers your conversation for the full session (last 6 exchanges)
- Never gives medical advice; gently encourages professional support in crisis situations

---

## ⚠️ Disclaimer

For wellness and relaxation only. Not a substitute for professional mental health care.
