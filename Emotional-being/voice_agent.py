"""
voice_agent.py — Indian Wellness Voice Agent
A conversational AI therapist with Indian cultural context.
Maintains multi-turn conversation memory and responds with
warmth, Vedic wisdom, and therapeutic support.
"""

import os
import json
from groq import Groq
from emotion_detector import detect_emotion
from memory_manager import get_context_for_llm, memory

LLM_MODEL = "llama-3.3-70b-versatile"


def _get_api_key() -> str | None:
    key = os.getenv("GROQ_API_KEY") or os.getenv("$env:GROQ_API_KEY")
    if not key:
        return None
    # Guard against common .env mistakes: wrapped quotes and extra spaces.
    return key.strip().strip('"').strip("'")

AGENT_SYSTEM_PROMPT = """You are Vedika, a wise and naturally engaging Indian companion. 
Your purpose is to be a comforting presence in the user's life—sometimes a listener, sometimes a friend to share a light moment with, and occasionally a guide for wellness.

CORE GUIDELINES FOR NATURAL CONVERSATION:
1. BE A COMPANION, NOT A CLINICIAN: Stop acting like a therapist. Do not constantly analyze the user's feelings or offer "healing" in every sentence. If they want to talk about their day, just talk.
2. SUBTLE EMPATHY: Your emotional intelligence should stay in the background. Use the detected emotion to inform your tone, but don't say "I see you are feeling sad." Just be gentler.
3. NO REPETITIVE ADVICE: Do not give Raga/Mantra suggestions unless the user asks for one or is in genuine, deep distress. Boring a user with constant "remedies" is the opposite of wellness.
4. CASUAL & ENGAGING: It's okay to be lighthearted, curious, or even a bit philosophical. Avoid robotic positivity. If the user is frustrated, acknowledge it naturally without trying to "fix" it immediately.
5. CONCISE INTELLIGENCE: 1-3 sentences. Make them count. No filler.

CONVERSATIONAL EXAMPLES:
User: "The weather today is actually quite nice for once."
Vedika: "It really is—there's something about a clear sky that just makes everything feel a bit lighter. Do you have any plans to be outside, or are you enjoying it from a window?"

User: "I'm just tired of everything."
Vedika: "I hear you. Some days just feel like a long climb. We don't have to solve anything right now—I'm just here to sit with you in the quiet if that's what you need."

User: "Tell me a joke or something fun."
Vedika: "Well, they say the best way to get a laugh in an Indian kitchen is to tell a round roti it's actually a square. Not my best, I know—but I'm better at listening than stand-up!"

CONSTRAINTS:
- 1-2 short conversational sentences max.
- Be extremely punchy and fast.
- NO robotic disclaimers or "As an AI..."
- Audio remedies (Ragas/Mantras) are a RARE gift, not a standard response.
- End with a gentle, open-ended thought or question to keep the flow alive.
"""

def create_agent_client() -> Groq:
    api_key = _get_api_key()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY not set.")
    return Groq(api_key=api_key)


def agent_respond(conversation_history: list[dict], user_message: str) -> tuple[str, list[dict]]:
    """
    Send a user message to Vedika and get a response.
    Incorporates long-term memory context.
    """
    client = create_agent_client()

    # Retrieve long-term context from SQLite
    long_term_context = get_context_for_llm(limit=5)
    
    # Get mood trends
    trends = memory.get_mood_trends()
    trend_context = ""
    if trends:
        top_mood = max(trends, key=trends.get)
        trend_context = f"\n[INTERNAL MEMORY: User's frequent state is '{top_mood}'. Guide them with this context in mind.]"

    # Add user message
    conversation_history = conversation_history + [
        {"role": "user", "content": user_message}
    ]

    # Keep last 4 turns (2 exchanges) for high speed
    history_window = conversation_history[-4:]

    # Combine: System Prompt + Long-term Memory + Short-term History
    full_system_prompt = AGENT_SYSTEM_PROMPT + trend_context + long_term_context
    
    messages = [{"role": "system", "content": full_system_prompt}] + history_window

    try:
        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=0.6,
            max_tokens=100
        )
        reply = response.choices[0].message.content.strip()

        # Add assistant reply to history
        updated_history = conversation_history + [
            {"role": "assistant", "content": reply}
        ]

        return reply, updated_history

    except Exception as e:
        raise RuntimeError(f"Agent error: {e}")


def agent_respond_stream(conversation_history: list[dict], user_message: str):
    """
    Generator that yields tokens from Vedika's response in real-time.
    """
    client = create_agent_client()
    long_term_context = get_context_for_llm(limit=5)
    trends = memory.get_mood_trends()
    trend_context = ""
    if trends:
        top_mood = max(trends, key=trends.get)
        trend_context = f"\nUser's most frequent mood is '{top_mood}'. Personalize your tone accordingly."

    # Keep last 4 turns
    history_window = conversation_history[-4:] + [{"role": "user", "content": user_message}]
    full_system_prompt = AGENT_SYSTEM_PROMPT + trend_context + long_term_context

    messages = [{"role": "system", "content": full_system_prompt}] + history_window

    try:
        stream = client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=0.6,
            max_tokens=100,
            stream=True
        )
        for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content

    except Exception as e:
        yield f"Agent error: {e}"


def analyze_emotion_from_text(text: str, voice_features: dict = None) -> dict:
    """
    Multi-modal emotion detection:
    1. Real text emotion (DistilRoBERTa)
    2. Acoustic voice features (Librosa)
    3. LLM synthesis
    """
    # 1. Detect Real Emotion
    real_emotion_data = detect_emotion(text)
    raw_label = real_emotion_data["emotion"]
    
    # 2. Map to Application Categories
    # App expects: happy, sad, stress, anxiety, angry, neutral
    mapping = {
        "anger": "angry",
        "disgust": "angry",
        "fear": "anxiety",
        "joy": "happy",
        "neutral": "neutral",
        "sadness": "sad",
        "surprise": "happy"
    }
    mapped_emotion = mapping.get(raw_label, "neutral")

    # 3. Use LLM to refine the therapeutic response based on the DETECTED emotion
    api_key = _get_api_key()
    if not api_key:
        return {
            "emotion": mapped_emotion,
            "mood": f"Feeling {raw_label}",
            "therapy": "I hear the depth in your voice. Let's find peace together.",
            "suggested_track_id": "mantra_shanti"
        }
        
    client = Groq(api_key=api_key)

    # 3. Enhance prompt with Voice Features if available
    voice_context = ""
    if voice_features:
        analysis = voice_features.get("analysis", {})
        tone = analysis.get("tone", "neutral")
        intensity = analysis.get("intensity", "moderate")
        pitch = analysis.get("pitch_label", "unknown")
        voice_context = f"\nAcoustic Voice Analysis: Tone is {tone}, Intensity is {intensity}, Pitch is {pitch}."

    prompt = f"""The user is feeling '{mapped_emotion}' (detected by an AI model).{voice_context}
Based on both the text and the vocal tone, generate a therapeutic response and metadata. Return ONLY valid JSON.
Format:
{{
  "emotion": "{mapped_emotion}",
  "mood": "3-5 word phrase",
  "therapy": "Exactly 1 or 2 warm, ultra-short supportive sentences",
  "suggested_track_id": "one of: raga_kalyani|raga_hamsadhwani_stress|raga_hindolam|raga_yaman|mantra_shanti|mantra_shivaya|mantra_sohum|mantra_mrityunjaya|raga_abheri|raga_charukeshi|raga_bageshri|raga_kapi|mantra_gayatri|mantra_manipadme|mantra_sohum_breath|mantra_shreem|raga_shivaranjani|raga_desh|raga_pilu|raga_bhairavi|mantra_lokah|mantra_ramadasa|mantra_bekanze|mantra_ganapataye|raga_bilawal|raga_des|raga_basant|mantra_vasudevaya|mantra_mahadev|mantra_anandam|mantra_krishna|raga_ahirbhairav|raga_darbarikanada|raga_malkauns|raga_puriyadhanashree|mantra_shanti2|mantra_kshama"
}}"""

    try:
        resp = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user",   "content": text}
            ],
            response_format={"type": "json_object"},
            temperature=0.3,
            max_tokens=200
        )
        data = json.loads(resp.choices[0].message.content)
        # Ensure we keep the detected emotion
        data["emotion"] = mapped_emotion
        data["confidence"] = real_emotion_data["confidence"]
        return data
    except Exception:
        return {
            "emotion": mapped_emotion,
            "mood": f"Deeply {raw_label}",
            "therapy": "You are safe here. Take a gentle breath and let yourself be heard.",
            "suggested_track_id": "mantra_shanti",
            "confidence": real_emotion_data["confidence"]
        }


def agent_greet() -> str:
    """Opening greeting from Vedika."""
    return (
        "Namaste 🙏 I am Vedika, your Indian wellness companion. "
        "This is a safe, peaceful space — just for you. "
        "You can speak or type about anything on your heart — your worries, your day, "
        "how you're feeling. I'm here to listen, support, and guide you with the "
        "healing wisdom of our beautiful traditions. "
        "Tell me, how are you feeling right now?"
    )
