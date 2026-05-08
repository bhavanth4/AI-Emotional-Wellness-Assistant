"""
app.py — Indian AI Emotional Wellness Assistant
Two modes: Quick Analysis + Vedika Voice Agent (interactive session)
"""

import streamlit as st
import time
import os
import re
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
load_dotenv(BASE_DIR / ".env.local")


def _has_api_key() -> bool:
    key = os.getenv("GROQ_API_KEY") or os.getenv("$env:GROQ_API_KEY")
    if not key:
        return False
    return bool(key.strip().strip('"').strip("'"))

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Vedika — Indian Wellness Assistant",
    page_icon="🕉️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;1,400&family=Nunito:wght@300;400;500;600&display=swap');

:root {
  --saffron:   #f97316;
  --gold:      #d4a017;
  --cream:     #fdf6e3;
  --deep:      #1a0a00;
  --mahogany:  #3d1a00;
  --lotus:     #e879a0;
  --jade:      #2d6a4f;
  --sky:       #4da8c7;
  --parchment: #f5e6c8;
  --muted:     #8a7560;
  --glow:      rgba(212,160,23,0.15);
}

html, body, [data-testid="stAppViewContainer"] {
  background: var(--deep);
  font-family: 'Nunito', sans-serif;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(ellipse at 0% 0%, rgba(61,26,0,0.9) 0%, transparent 55%),
    radial-gradient(ellipse at 100% 100%, rgba(26,10,0,1) 0%, transparent 60%),
    radial-gradient(ellipse at 50% 30%, rgba(212,160,23,0.06) 0%, transparent 50%),
    #100800;
}

[data-testid="block-container"] { padding-top: 1.5rem; }

/* ── Rangoli border ── */
.rangoli-header {
  text-align: center;
  padding: 1.8rem 0 1rem;
  position: relative;
}
.rangoli-header::before {
  content: '✦ ✦ ✦';
  display: block;
  color: var(--gold);
  font-size: 0.8rem;
  letter-spacing: 1rem;
  opacity: 0.6;
  margin-bottom: 1rem;
}
.rangoli-header h1 {
  font-family: 'Playfair Display', serif;
  font-size: 2.6rem;
  font-weight: 400;
  color: var(--parchment);
  letter-spacing: 0.04em;
  margin: 0;
  line-height: 1.15;
}
.rangoli-header h1 em {
  font-style: italic;
  color: var(--gold);
}
.rangoli-header p {
  font-family: 'Nunito', sans-serif;
  color: var(--muted);
  font-size: 0.88rem;
  margin-top: 0.5rem;
  letter-spacing: 0.08em;
}
.mandala-divider {
  text-align: center;
  color: var(--gold);
  font-size: 1.1rem;
  letter-spacing: 0.5rem;
  opacity: 0.5;
  margin: 0.8rem 0 1.5rem;
}

/* ── Mode tabs ── */
.mode-tab {
  display: inline-block;
  padding: 0.55rem 1.4rem;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  cursor: pointer;
  transition: all 0.2s;
}
.mode-active {
  background: linear-gradient(135deg, var(--saffron), var(--gold));
  color: var(--deep);
}
.mode-inactive {
  background: rgba(255,255,255,0.05);
  color: var(--muted);
  border: 1px solid rgba(255,255,255,0.08);
}

/* ── Cards ── */
.card {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(212,160,23,0.15);
  border-radius: 16px;
  padding: 1.4rem 1.6rem;
  margin: 0.8rem 0;
  backdrop-filter: blur(8px);
}
.card-sm {
  background: rgba(255,255,255,0.025);
  border: 1px solid rgba(255,255,255,0.06);
  border-radius: 12px;
  padding: 1rem 1.2rem;
  margin: 0.5rem 0;
}
.card-label {
  font-size: 0.68rem;
  font-weight: 600;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--gold);
  opacity: 0.7;
  margin-bottom: 0.45rem;
}
.card-value {
  color: var(--parchment);
  font-size: 0.98rem;
  line-height: 1.65;
}

/* ── Emotion badges ── */
.ebadge {
  display: inline-block;
  padding: 0.28rem 1rem;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  letter-spacing: 0.06em;
}
.e-happy   { background:rgba(251,191,36,.15);  color:#fbbf24; border:1px solid rgba(251,191,36,.3); }
.e-sad     { background:rgba(96,165,250,.15);  color:#60a5fa; border:1px solid rgba(96,165,250,.3); }
.e-stress  { background:rgba(249,115,22,.15);  color:#f97316; border:1px solid rgba(249,115,22,.3); }
.e-anxiety { background:rgba(234,179,8,.15);   color:#eab308; border:1px solid rgba(234,179,8,.3); }
.e-angry   { background:rgba(239,68,68,.15);   color:#ef4444; border:1px solid rgba(239,68,68,.3); }
.e-neutral { background:rgba(212,160,23,.15);  color:#d4a017; border:1px solid rgba(212,160,23,.3); }

/* ── Audio track cards ── */
.track-card {
  background: rgba(212,160,23,0.05);
  border: 1px solid rgba(212,160,23,0.18);
  border-radius: 14px;
  padding: 1rem 1.2rem;
  margin: 0.5rem 0;
  transition: border-color 0.2s;
}
.track-card:hover { border-color: rgba(212,160,23,0.4); }
.track-name { color: var(--parchment); font-weight: 600; font-size: 0.95rem; }
.track-desc { color: var(--muted); font-size: 0.8rem; margin-top: 0.2rem; line-height: 1.4; }
.track-raga {
  color: var(--gold);
  font-size: 0.76rem;
  margin-top: 0.35rem;
  line-height: 1.35;
  font-style: italic;
  opacity: 0.92;
}
.track-benefit { color: #6ee7b7; font-size: 0.78rem; margin-top: 0.3rem; }
.cat-header {
  font-family: 'Playfair Display', serif;
  color: var(--gold);
  font-size: 1.05rem;
  font-weight: 400;
  margin: 1.2rem 0 0.6rem;
  padding-left: 0.2rem;
  border-left: 2px solid var(--saffron);
  padding-left: 0.8rem;
}

/* ── Chat interface ── */
.chat-wrap {
  max-height: 480px;
  overflow-y: auto;
  padding: 0.5rem 0;
  scrollbar-width: thin;
  scrollbar-color: rgba(212,160,23,0.2) transparent;
}
.msg-user {
  display: flex;
  justify-content: flex-end;
  margin: 0.6rem 0;
}
.msg-assistant {
  display: flex;
  justify-content: flex-start;
  margin: 0.6rem 0;
}
.bubble-user {
  background: linear-gradient(135deg, rgba(249,115,22,0.25), rgba(212,160,23,0.2));
  border: 1px solid rgba(249,115,22,0.3);
  border-radius: 18px 18px 4px 18px;
  padding: 0.75rem 1.1rem;
  max-width: 75%;
  color: var(--parchment);
  font-size: 0.9rem;
  line-height: 1.55;
}
.bubble-assistant {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(212,160,23,0.15);
  border-radius: 18px 18px 18px 4px;
  padding: 0.75rem 1.1rem;
  max-width: 80%;
  color: #e2d9cc;
  font-size: 0.9rem;
  line-height: 1.6;
}
.bubble-name {
  font-size: 0.7rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  margin-bottom: 0.3rem;
}
.name-ananya { color: var(--gold); }
.name-you    { color: var(--saffron); text-align: right; }

/* ── Status banners ── */
.banner-success {
  background: rgba(52,211,153,0.08);
  border: 1px solid rgba(52,211,153,0.2);
  border-radius: 10px;
  padding: 0.7rem 1.2rem;
  color: #34d399;
  font-size: 0.85rem;
  text-align: center;
  margin: 0.5rem 0;
}
.banner-error {
  background: rgba(251,113,133,0.08);
  border: 1px solid rgba(251,113,133,0.2);
  border-radius: 10px;
  padding: 0.7rem 1.2rem;
  color: #fb7185;
  font-size: 0.85rem;
  text-align: center;
  margin: 0.5rem 0;
}
.recording-dot {
  display:inline-block; width:9px; height:9px;
  background:#fb7185; border-radius:50%;
  animation: blink 0.9s ease-in-out infinite;
  margin-right: 6px;
}
@keyframes blink { 0%,100%{opacity:1;transform:scale(1)} 50%{opacity:.3;transform:scale(.75)} }

.freq-big {
  font-family:'Playfair Display',serif;
  font-size:2rem; color:var(--gold);
  font-weight:400;
}

/* ── Buttons ── */
.stButton>button {
  border-radius: 12px !important;
  font-family: 'Nunito', sans-serif !important;
  font-weight: 600 !important;
  letter-spacing: 0.04em !important;
  transition: all 0.18s !important;
  border: none !important;
}
.stButton>button:hover { transform:translateY(-1px) !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: rgba(26,10,0,0.95) !important;
  border-right: 1px solid rgba(212,160,23,0.12) !important;
}

/* ── Text inputs ── */
.stTextInput>div>div>input, .stTextArea textarea {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid rgba(212,160,23,0.2) !important;
  border-radius: 12px !important;
  color: var(--parchment) !important;
  font-family: 'Nunito', sans-serif !important;
}

/* ── Misc ── */
#MainMenu, footer, header { visibility: hidden; }
hr { border-color: rgba(212,160,23,0.1); }

.ananya-intro {
  background: linear-gradient(135deg, rgba(212,160,23,0.08), rgba(249,115,22,0.05));
  border: 1px solid rgba(212,160,23,0.2);
  border-radius: 16px;
  padding: 1.2rem 1.5rem;
  margin-bottom: 1rem;
}
.ananya-name {
  font-family: 'Playfair Display', serif;
  font-size: 1.3rem;
  color: var(--gold);
  margin-bottom: 0.2rem;
}
.ananya-tagline { color: var(--muted); font-size: 0.83rem; }

.session-stat {
  text-align: center;
  padding: 0.6rem;
}
.stat-num { font-family:'Playfair Display',serif; font-size:1.6rem; color:var(--gold); }
.stat-lbl { font-size:0.7rem; color:var(--muted); letter-spacing:0.08em; text-transform:uppercase; }
</style>
""", unsafe_allow_html=True)

# ── Imports ─────────────────────────────────────────────────────────────────
import requests
from ptt_component import push_to_talk
from tts import speak_text, stop_speaking
from indian_audio import (
    CATALOG, get_tracks_for_emotion, get_catalog_by_category,
    get_track, EMOTION_PRIMARY
)

BACKEND_URL = os.getenv("VEDIKA_BACKEND_URL", "http://localhost:8000")

# ── API Helpers ─────────────────────────────────────────────────────────────

def api_transcribe(file_path: str, noise_reduce: bool = True):
    with open(file_path, "rb") as f:
        files = {"file": f}
        params = {"noise_reduce": noise_reduce}
        resp = requests.post(f"{BACKEND_URL}/transcribe", files=files, params=params)
        resp.raise_for_status()
        return resp.json()

def api_analyze_emotion(text: str, voice_features: dict = None):
    payload = {"text": text, "voice_features": voice_features}
    resp = requests.post(f"{BACKEND_URL}/analyze-emotion", json=payload)
    resp.raise_for_status()
    return resp.json()

def api_chat_stream(history: list, message: str):
    payload = {"history": history, "message": message}
    with requests.post(f"{BACKEND_URL}/chat/stream", json=payload, stream=True) as r:
        r.raise_for_status()
        for chunk in r.iter_content(chunk_size=None):
            if chunk:
                yield chunk.decode("utf-8")

def api_save_memory(user_text, assistant_text, emotion_data):
    payload = {
        "user_text": user_text,
        "assistant_text": assistant_text,
        "emotion_data": emotion_data
    }
    requests.post(f"{BACKEND_URL}/memory/save", json=payload)

def api_get_trends():
    try:
        resp = requests.get(f"{BACKEND_URL}/memory/trends")
        return resp.json()
    except:
        return {}

def api_greet():
    resp = requests.get(f"{BACKEND_URL}/greet")
    return resp.json().get("greeting", "Namaste!")

# ── Session state ────────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "mode": "agent",          # "quick" | "agent"
        # Quick analysis
        "qa_result": None,
        "qa_transcript": None,
        "qa_error": None,
        "qa_history": [],
        # Agent
        "agent_history": [],      # [{role, content}]
        "agent_messages": [],     # display [{who, text, ts}]
        "agent_started": False,
        "agent_emotion": "neutral",
        "agent_suggested_track": None,
        "agent_error": None,
        # Audio
        "playing_track": None,
        "session_turns": 0,
        "noise_reduction": True,  # Default to ON
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

# ── Recommendation helpers ───────────────────────────────────────────────────
def _resolve_recommended_track(emotion: str, suggested_id: str | None):
    """
    Resolve the best playable track for an emotion.
    Priority: LLM suggestion -> emotion default mapping.
    """
    if suggested_id:
        try:
            return get_track(suggested_id), "ai"
        except Exception:
            pass

    fallback_ids = EMOTION_PRIMARY.get((emotion or "neutral").lower(), EMOTION_PRIMARY["neutral"])
    for tid in fallback_ids:
        try:
            return get_track(tid), "emotion"
        except Exception:
            continue
    return get_track("mantra_shanti"), "default"


def _track_raga_html(track) -> str:
    """Optional rāga / samay / thāṭ line for classical tracks."""
    raga = getattr(track, "raga", None)
    if not raga:
        return ""
    sam = getattr(track, "samay", None) or ""
    th = getattr(track, "thaat", None) or ""
    parts = [f"Rāga {raga}"]
    if sam:
        parts.append(sam)
    if th:
        parts.append(th)
    return f'<div class="track-raga">{" · ".join(parts)}</div>'




# ── API key check ────────────────────────────────────────────────────────────
api_ok = _has_api_key()

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="rangoli-header">
  <h1>🕉️ <em>Vedika</em> — Indian Wellness Assistant</h1>
  <p>VOICE · MANTRA · RAGA</p>
</div>
<div class="mandala-divider">❧ ☸ ❧</div>
""", unsafe_allow_html=True)

if not api_ok:
    st.markdown(
        '<div class="banner-error">⚠️ GROQ_API_KEY not set. '
        'PowerShell: <code>$env:GROQ_API_KEY="your_key"</code> · '
        'macOS/Linux: <code>export GROQ_API_KEY=your_key</code></div>',
        unsafe_allow_html=True
    )
    st.stop()

# ── Sidebar Settings ────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Audio Settings")
    st.session_state.noise_reduction = st.toggle(
        "Noise Reduction", 
        value=st.session_state.noise_reduction,
        help="Reduces background noise and normalizes volume for better AI accuracy."
    )
    st.divider()
    if st.button("🛑 STOP SPEAKING", use_container_width=True, type="primary"):
        stop_speaking()
    st.divider()
    
    # ── Mood Trends ──
    st.markdown("### 📊 Mood History & Trends")
    trends = api_get_trends()
    if trends:
        for mood, count in list(trends.items())[:3]:
            st.markdown(f"**{mood.capitalize()}**: {'●' * count}")
        if st.button("🗑️ Clear Memory", use_container_width=True):
            # This would ideally be an API call, but we can do local for now
            if os.path.exists("vedika_memory.db"):
                os.remove("vedika_memory.db")
                st.rerun()
    else:
        st.info("No memory yet. Connect to backend to see trends.")
        
    st.divider()
    st.markdown("### ℹ️ About Vedika")
    st.info("Vedika uses local deep learning models for emotion detection and voice processing.")

# ── Mode selector ────────────────────────────────────────────────────────────
col_m1, col_m2, col_m3 = st.columns([1, 1, 2])
with col_m1:
    if st.button("💬  Talk with Vedika", use_container_width=True,
                 type="primary" if st.session_state.mode == "agent" else "secondary"):
        st.session_state.mode = "agent"
        st.rerun()
with col_m2:
    if st.button("⚡  Quick Analysis", use_container_width=True,
                 type="primary" if st.session_state.mode == "quick" else "secondary"):
        st.session_state.mode = "quick"
        st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# MODE 1 — VOICE AGENT (Interactive Session with Vedika)
# ════════════════════════════════════════════════════════════════════════════

if st.session_state.mode == "agent":

    # ── Two-column layout ────────────────────────────────────────────────────
    chat_col, audio_col = st.columns([3, 2], gap="large")

    with chat_col:
        # ── Vedika intro ──
        st.markdown("""
        <div class="ananya-intro">
          <div class="ananya-name">🌺 Vedika</div>
          <div class="ananya-tagline">Your Indian Wellness Companion · Speaks Sanskrit, Vedic wisdom & modern care</div>
        </div>
        """, unsafe_allow_html=True)

        # ── Start session ──
        if not st.session_state.agent_started:
            if st.button("✦ Begin Sacred Space", use_container_width=True):
                greeting = api_greet()
                st.session_state.agent_messages = [
                    {
                        "who": "ananya",
                        "text": greeting,
                        "ts": datetime.now().strftime("%H:%M")
                    }
                ]
                st.session_state.agent_history = [
                    {"role": "assistant", "content": greeting}
                ]
                st.session_state.agent_started = True
                speak_text(greeting, emotion="happy")
                st.rerun()
        else:
            # ── Chat window ──────────────────────────────────────────────────
            chat_html = '<div class="chat-wrap" id="chat-scroll">'
            for msg in st.session_state.agent_messages:
                if msg["who"] == "ananya":
                    chat_html += f"""
                    <div class="msg-assistant">
                      <div>
                        <div class="bubble-name name-ananya">✦ VEDIKA &nbsp;{msg['ts']}</div>
                        <div class="bubble-assistant">{msg['text']}</div>
                      </div>
                    </div>"""
                else:
                    chat_html += f"""
                    <div class="msg-user">
                      <div>
                        <div class="bubble-name name-you">YOU &nbsp;{msg['ts']} ✦</div>
                        <div class="bubble-user">{msg['text']}</div>
                      </div>
                    </div>"""
            chat_html += '</div>'
            st.markdown(chat_html, unsafe_allow_html=True)

            # ── Input area ───────────────────────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            inp_col1, inp_col2, inp_col3 = st.columns([4, 1, 1])

            with inp_col1:
                user_text = st.text_input(
                    "Type your message…",
                    key="agent_text_input",
                    placeholder="Share what's on your mind…",
                    label_visibility="collapsed"
                )

            with inp_col2:
                send_clicked = st.button("Send ➤", use_container_width=True, type="primary")

            with inp_col3:
                audio_bytes = push_to_talk(key="agent_ptt")

            # ── Voice input ──────────────────────────────────────────────────
            if audio_bytes:
                with st.spinner("Transcribing audio..."):
                    try:
                        with open("voice.wav", "wb") as f:
                            f.write(audio_bytes)
                        
                        # 1. API Call: Transcribe & Extract Features in one go
                        with st.spinner("Processing audio & vocal tone..."):
                            api_res = api_transcribe(
                                "voice.wav", 
                                noise_reduce=st.session_state.noise_reduction
                            )
                            transcript = api_res.get("transcript", "")
                            
                            if not transcript:
                                st.warning("Vedika couldn't hear you clearly. Please try again.")
                                st.session_state["_voice_input"] = None
                                st.stop()
                                
                            st.session_state["_voice_features"] = api_res.get("voice_features")
                            st.session_state["_voice_input"] = transcript
                        
                        st.rerun()
                    except Exception as e:
                        st.markdown(f'<div class="banner-error">🎙️ {e}</div>', unsafe_allow_html=True)

            # Absorb voice input
            if "_voice_input" in st.session_state:
                user_text = st.session_state.pop("_voice_input")
                send_clicked = True

            # ── Process message ──────────────────────────────────────────────
            if send_clicked and user_text and user_text.strip():
                msg = user_text.strip()
                ts  = datetime.now().strftime("%H:%M")
                
                # IMPORTANT: Stop any ongoing speech before starting a new interaction
                stop_speaking()


                # Add user message to display
                st.session_state.agent_messages.append({
                    "who": "you", "text": msg, "ts": ts
                })

                # Emotion analysis (background via API)
                try:
                    voice_feats = st.session_state.pop("_voice_features", None)
                    emo_data = api_analyze_emotion(msg, voice_features=voice_feats)
                    detected_emotion = emo_data.get("emotion", "neutral")
                    st.session_state.agent_emotion = detected_emotion
                    st.session_state.agent_confidence = emo_data.get("confidence", 0.0)
                    track_id = emo_data.get("suggested_track_id", "om_chant")
                    st.session_state.agent_suggested_track = track_id

                except Exception:
                    pass

                # Vedika response
                with st.spinner("Vedika is reflecting…"):
                    try:
                        # 1. Start streaming response via API
                        full_reply = ""
                        sentence_buffer = ""
                        
                        st.markdown("✦ **VEDIKA is speaking...**")
                        t_placeholder = st.empty()
                        
                        for token in api_chat_stream(st.session_state.agent_history, msg):
                            full_reply += token
                            sentence_buffer += token
                            t_placeholder.markdown(f'<div class="bubble-assistant">{full_reply}▌</div><div style="font-size:0.75rem;color:var(--gold);margin-top:0.3rem">✦ Vedika is speaking... (Tap Stop in sidebar to interrupt)</div>', unsafe_allow_html=True)
                            
                            if any(p in token for p in [".", "!", "?", "\n"]):
                                if len(sentence_buffer.strip()) > 5:
                                    speak_text(sentence_buffer.strip(), emotion=detected_emotion)
                                    sentence_buffer = ""
                        
                        # Final audio flush
                        if sentence_buffer.strip():
                            speak_text(sentence_buffer.strip(), emotion=detected_emotion)
                            
                        # 2. Update history and message display
                        st.session_state.agent_history.append({"role": "assistant", "content": full_reply})
                        st.session_state.agent_messages.append({
                            "who": "ananya", 
                            "text": full_reply, 
                            "ts": datetime.now().strftime("%H:%M")
                        })
                        st.session_state.session_turns += 1
                        st.session_state.agent_error = None
                        
                        # PERSISTENCE: Save to long-term memory via API
                        api_save_memory(msg, full_reply, emo_data)
                        
                        # Force refresh to show the final bubble correctly
                        st.rerun()
                        
                    except Exception as e:
                        st.session_state.agent_error = str(e)

                st.rerun()

            if st.session_state.agent_error:
                st.markdown(f'<div class="banner-error">⚠️ {st.session_state.agent_error}</div>', unsafe_allow_html=True)

            # ── Session controls ─────────────────────────────────────────────
            st.markdown("<br>", unsafe_allow_html=True)
            ctrl1, ctrl2, ctrl3 = st.columns(3)

            with ctrl1:
                if st.button("🔊 Speak Last Reply", use_container_width=True):
                    last_ananya = [m for m in st.session_state.agent_messages if m["who"] == "ananya"]
                    if last_ananya:
                        with st.spinner("Speaking…"):
                            emo = st.session_state.agent_emotion
                            speak_text(last_ananya[-1]["text"], emotion=emo)

            with ctrl2:
                if st.button("🔄 New Session", use_container_width=True):
                    stop_speaking() # Stop audio if starting over
                    for k in ["agent_history","agent_messages","agent_started",
                              "agent_emotion","agent_suggested_track","session_turns"]:
                        st.session_state[k] = [] if "history" in k or "messages" in k else (
                            False if k == "agent_started" else
                            0 if k == "session_turns" else "neutral" if "emotion" in k else None
                        )
                    st.rerun()

            with ctrl3:
                turns = st.session_state.session_turns
                st.markdown(f"""
                <div class="session-stat">
                  <div class="stat-num">{turns}</div>
                  <div class="stat-lbl">Exchanges</div>
                </div>
                """, unsafe_allow_html=True)

    # ── Right col: Audio panel ───────────────────────────────────────────────
    with audio_col:
        # Emotion-based recommendations
        emotion = st.session_state.agent_emotion
        suggested_id = st.session_state.agent_suggested_track

        if st.session_state.agent_started and st.session_state.session_turns > 0:
            # Get confidence if available
            confidence = st.session_state.get("agent_confidence", 0.0)
            conf_html = f'<div style="font-size:0.7rem;color:var(--muted);margin-top:0.3rem">Confidence: {int(confidence*100)}%</div>' if confidence > 0 else ""

            st.markdown(f"""
            <div class="card" style="margin-bottom:1rem">
              <div class="card-label">🧭 Detected Mood</div>
              <span class="ebadge e-{emotion}">{emotion.upper()}</span>
              {conf_html}
              <div style="margin-top:0.7rem;font-size:0.8rem;color:var(--muted)">
                Recommended tracks update as you speak
              </div>
            </div>
            """, unsafe_allow_html=True)

        # Suggested track (LLM + emotion-aware fallback)
        if st.session_state.agent_started and st.session_state.session_turns > 0:
            rec_track, rec_source = _resolve_recommended_track(emotion, suggested_id)
            rec_label = "✦ Vedika's Pick" if rec_source == "ai" else "✦ Mood-Based Pick"
            st.markdown(f"""
            <div class="track-card" style="border-color:rgba(249,115,22,0.4)">
              <div style="font-size:0.65rem;color:var(--saffron);font-weight:700;
                          letter-spacing:.1em;text-transform:uppercase;margin-bottom:.4rem">
                {rec_label}
              </div>
              <div class="track-name">{rec_track.icon} {rec_track.name}</div>
              {_track_raga_html(rec_track)}
              <div class="track-desc">{rec_track.description}</div>
              <div class="track-benefit">✓ {rec_track.benefit}</div>
            </div>
            """, unsafe_allow_html=True)
            st.video(rec_track.youtube_url)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── All 4 emotion-matched tracks ─────────────────────────────────────
        matched = get_tracks_for_emotion(emotion)
        st.markdown('<div class="cat-header">🎵 Healing for Your Mood</div>', unsafe_allow_html=True)

        for track in matched:
            with st.expander(f"{track.icon} {track.name}", expanded=False):
                st.markdown(f"""
                {_track_raga_html(track)}
                <div class="track-desc">{track.description}</div>
                <div class="track-benefit" style="margin-top:.3rem">✓ {track.benefit}</div>
                """, unsafe_allow_html=True)
                st.video(track.youtube_url)




# ════════════════════════════════════════════════════════════════════════════
# MODE 2 — QUICK ANALYSIS
# ════════════════════════════════════════════════════════════════════════════

else:
    left_col, right_col = st.columns([2, 3], gap="large")

    with left_col:
        st.markdown("""
        <div class="card" style="text-align:center;padding:1.8rem">
          <div style="font-size:2.2rem;margin-bottom:.5rem">🎤</div>
          <div style="font-family:'Playfair Display',serif;font-size:1.1rem;
                      color:var(--parchment);margin-bottom:.4rem">Voice Snapshot</div>
          <div style="color:var(--muted);font-size:0.82rem">
            Tap to speak (auto-stops) · Instant emotion analysis · Indian healing prescription
          </div>
        </div>
        """, unsafe_allow_html=True)

        rec_btn, reset_btn = st.columns([3, 1])
        with rec_btn:
            audio_bytes = push_to_talk(key="qa_ptt")
        with reset_btn:
            if st.button("↺", use_container_width=True):
                st.session_state.qa_result = None
                st.session_state.qa_transcript = None
                st.session_state.qa_error = None
                st.rerun()

        # ── Pipeline ─────────────────────────────────────────────────────────
        if audio_bytes:
            st.session_state.qa_error = None
            st.session_state.qa_result = None

            with st.spinner("Processing audio…"):
                try:
                    with open("voice.wav", "wb") as f:
                        f.write(audio_bytes)
                    
                    # 1. API Call: Transcribe & Extract Features
                    api_res = api_transcribe("voice.wav", noise_reduce=st.session_state.noise_reduction)
                    transcript = api_res.get("transcript", "")
                    
                    if not transcript:
                        st.session_state.qa_error = "Vedika couldn't hear any speech. Please speak closer to the mic."
                    else:
                        st.session_state.qa_transcript = transcript
                        st.session_state["_voice_features_qa"] = api_res.get("voice_features")
                            
                except Exception as e:
                    st.session_state.qa_error = str(e)

            if not st.session_state.qa_error:
                with st.spinner("Analysing emotional state…"):
                    try:
                        voice_feats = st.session_state.pop("_voice_features_qa", None)
                        result = api_analyze_emotion(st.session_state.qa_transcript, voice_features=voice_feats)
                        st.session_state.qa_result = result

                        st.session_state.qa_history.insert(0, {
                            "ts": datetime.now().strftime("%H:%M"),
                            "emotion": result["emotion"],
                            "mood": result["mood"]
                        })
                        if len(st.session_state.qa_history) > 6:
                            st.session_state.qa_history = st.session_state.qa_history[:6]
                        
                        # PERSISTENCE via API
                        api_save_memory(st.session_state.qa_transcript, result.get("therapy", ""), result)
                        
                    except Exception as e:
                        st.session_state.qa_error = str(e)

            if not st.session_state.qa_error:
                st.markdown('<div class="banner-success">✓ Analysis complete</div>', unsafe_allow_html=True)

        if st.session_state.qa_error:
            st.markdown(f'<div class="banner-error">⚠️ {st.session_state.qa_error}</div>', unsafe_allow_html=True)

        # ── Results ───────────────────────────────────────────────────────────
        if st.session_state.qa_result:
            r = st.session_state.qa_result
            em = r["emotion"]

            st.markdown(f"""
            <div class="card-sm">
              <div class="card-label">📝 You Said</div>
              <div class="card-value" style="font-style:italic">"{st.session_state.qa_transcript}"</div>
            </div>
            """, unsafe_allow_html=True)

            c1, c2 = st.columns(2)
            with c1:
                conf = r.get("confidence", 0.0)
                st.markdown(f"""
                <div class="card-sm">
                  <div class="card-label">😊 Emotion</div>
                  <span class="ebadge e-{em}">{em.upper()}</span>
                  <div style="font-size:0.65rem;color:var(--muted);margin-top:0.3rem">AI Confidence: {int(conf*100)}%</div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                st.markdown(f"""
                <div class="card-sm">
                  <div class="card-label">🧩 Mood</div>
                  <div class="card-value" style="font-style:italic;font-size:.88rem">{r['mood']}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown(f"""
            <div class="card" style="border-color:rgba(212,160,23,.25)">
              <div class="card-label">💬 Wellness Message</div>
              <div class="card-value">{r['therapy']}</div>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🔊 Speak Message", use_container_width=True):
                with st.spinner("Speaking…"):
                    speak_text(r["therapy"], emotion=em)

        # Mood history
        if st.session_state.qa_history:
            with st.expander("📊 Session History"):
                for h in st.session_state.qa_history:
                    st.markdown(f"""
                    <div style="display:flex;gap:.8rem;align-items:center;padding:.4rem 0;
                                border-bottom:1px solid rgba(255,255,255,.05);font-size:.83rem">
                      <span style="color:#4b5563;min-width:44px">{h['ts']}</span>
                      <span class="ebadge e-{h['emotion']}" style="font-size:.7rem;padding:.12rem .65rem">{h['emotion']}</span>
                      <span style="color:#9ca3af">{h['mood']}</span>
                    </div>
                    """, unsafe_allow_html=True)

    # ── Right col: Full audio catalog ──────────────────────────────────────
    with right_col:
        # Emotion-matched recommendation
        if st.session_state.qa_result:
            emo = st.session_state.qa_result["emotion"]
            track_id = st.session_state.qa_result.get("suggested_track_id", "om_chant")
            rec, rec_source = _resolve_recommended_track(emo, track_id)
            rec_label = "✦ Prescribed For Your State" if rec_source == "ai" else "✦ Emotion-Based Recommendation"
            st.markdown(f"""
            <div class="track-card" style="border-color:rgba(249,115,22,.45);margin-bottom:1rem">
              <div style="font-size:.65rem;color:var(--saffron);font-weight:700;letter-spacing:.1em;
                          text-transform:uppercase;margin-bottom:.3rem">{rec_label}</div>
              <div class="track-name">{rec.icon} {rec.name}</div>
              {_track_raga_html(rec)}
              <div class="track-desc">{rec.description}</div>
              <div class="track-benefit">✓ {rec.benefit}</div>
            </div>
            """, unsafe_allow_html=True)
            st.video(rec.youtube_url)

        # ── Full catalog by category ──────────────────────────────────────
        st.markdown('<div class="cat-header" style="margin-top:.5rem">🎵 Indian Healing Audio Library</div>', unsafe_allow_html=True)

        CAT_LABELS = {
            "mantra":    "🕉️  Mantras",
            "classical": "🎶  Indian Classical"
        }

        grouped = get_catalog_by_category()

        for cat_key in ["mantra", "classical"]:
            tracks = grouped.get(cat_key, [])
            if not tracks:
                continue
            st.markdown(f'<div class="cat-header">{CAT_LABELS[cat_key]}</div>', unsafe_allow_html=True)

            for track in tracks:
                tc1, tc2 = st.columns([3, 1])
                with tc1:
                    st.markdown(f"""
                    <div class="track-card">
                      <div class="track-name">{track.icon} {track.name}</div>
                      {_track_raga_html(track)}
                      <div class="track-desc">{track.description}</div>
                      <div class="track-benefit">✓ {track.benefit}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with tc2:
                    st.video(track.youtube_url)




# ── Footer ────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin-top:3rem;padding-bottom:2rem">
  <div class="mandala-divider" style="margin-bottom:.8rem">❧ ☸ ❧</div>
  <p style="color:#374151;font-size:.72rem;letter-spacing:.1em">
    VEDIKA WELLNESS · NADA BRAHMA — SOUND IS DIVINE · NOT A SUBSTITUTE FOR PROFESSIONAL CARE
  </p>
</div>
""", unsafe_allow_html=True)
