"""
indian_audio.py — Indian Therapeutic Audio Engine
Provides catalog for YouTube-based Mantras and Ragas categorized by emotion.
"""

from dataclasses import dataclass
from typing import Optional

@dataclass
class AudioTrack:
    id: str
    name: str
    category: str
    emotion_tags: list
    description: str
    benefit: str
    icon: str
    youtube_url: str

CATALOG = [
    # Stress - Ragas
    AudioTrack("raga_kalyani", "Kalyani", "raga", ["stress"], "A beautiful and uplifting evening raga.", "Eases stress and brings mental clarity.", "🪕", "https://www.youtube.com/watch?v=oIPu7usCqTY"),
    AudioTrack("raga_hamsadhwani_stress", "Hamsadhwani", "raga", ["stress", "happy"], "Auspicious pentatonic scale.", "Clears mental fatigue and energizes the mind.", "🎶", "https://www.youtube.com/watch?v=22n8p2wExxw"),
    AudioTrack("raga_hindolam", "Hindolam", "raga", ["stress"], "A soothing pentatonic raga.", "Deeply calming for stressed nerves.", "🪕", "https://www.youtube.com/watch?v=WoMKiQzZxcg"),
    AudioTrack("raga_yaman", "Yaman", "raga", ["stress"], "Expansive and peaceful evening raga.", "Softens rumination and provides deep comfort.", "🪕", "https://www.youtube.com/watch?v=ed4SIvGjqNI"),
    
    # Stress - Mantras
    AudioTrack("mantra_shanti", "Om Shanti Shanti Shanti", "mantra", ["stress"], "The universal prayer for peace.", "Calms the nervous system.", "🕉️", "https://www.youtube.com/watch?v=drftiShic0w"),
    AudioTrack("mantra_shivaya", "Om Namah Shivaya", "mantra", ["stress"], "Panchakshara mantra for inner stillness.", "Grounds the mind and dissolves tension.", "🔱", "https://www.youtube.com/watch?v=jQZZs8fqPIE"),
    AudioTrack("mantra_sohum", "So Hum", "mantra", ["stress"], "The breath mantra 'I am that'.", "Synchronizes breath and thought.", "💨", "https://www.youtube.com/watch?v=2Pft4r9MGh0"),
    AudioTrack("mantra_mrityunjaya", "Maha Mrityunjaya Mantra", "mantra", ["stress", "sad"], "Shiva's healing and protective mantra.", "Releases deep-seated fears.", "🔱", "https://www.youtube.com/watch?v=BCrqOQXdPr4"),

    # Anxiety - Ragas
    AudioTrack("raga_abheri", "Abheri", "raga", ["anxiety"], "A soulful and soothing raga.", "Soothes anxious thoughts and brings tranquility.", "🎵", "https://www.youtube.com/watch?v=wDTQcds8Ij4"),
    AudioTrack("raga_charukeshi", "Charukeshi", "raga", ["anxiety"], "A raga with deep pathos and devotion.", "Helps release pent-up emotional anxiety.", "🎶", "https://www.youtube.com/watch?v=BcjDBjFwu7w"),
    AudioTrack("raga_bageshri", "Bageshri", "raga", ["anxiety"], "A late-night raga of gentle longing.", "Cools the mind before sleep.", "🪕", "https://www.youtube.com/watch?v=u6Hg1flLgAg"),
    AudioTrack("raga_kapi", "Kapi", "raga", ["anxiety"], "A lively yet deeply moving scale.", "Brings warmth and reassurance.", "🎵", "https://www.youtube.com/watch?v=4yv4ea1pFp4&t=64s"),
    
    # Anxiety - Mantras
    AudioTrack("mantra_gayatri", "Gayatri Mantra", "mantra", ["anxiety"], "Sacred Vedic prayer for illumination.", "Dispels dark thoughts and panic.", "🌞", "https://www.youtube.com/watch?v=nwRoHC83wx0"),
    AudioTrack("mantra_manipadme", "Om Mani Padme Hum", "mantra", ["anxiety", "angry"], "Buddhist mantra of compassion.", "Cultivates inner peace and patience.", "🌸", "https://www.youtube.com/watch?v=r31Sm2o8Uvg"),
    AudioTrack("mantra_sohum_breath", "So Hum (Breath Meditation)", "mantra", ["anxiety"], "Guided breath awareness.", "Slows heart rate and panic responses.", "💨", "https://www.youtube.com/watch?v=kUCGsgVwxDg"),
    AudioTrack("mantra_shreem", "Om Shreem Hreem", "mantra", ["anxiety"], "Mantra for abundance and security.", "Replaces worry with faith.", "🌺", "https://www.youtube.com/watch?v=h2C4FqeLpM4"),

    # Sadness - Ragas
    AudioTrack("raga_shivaranjani", "Shivaranjani", "raga", ["sad"], "A poignant pentatonic raga.", "Touches the soul and allows grief to flow naturally.", "🎵", "https://www.youtube.com/watch?v=gf00KyICEjQ"),
    AudioTrack("raga_desh", "Desh", "raga", ["sad"], "A romantic and evocative evening scale.", "Uplifts a heavy heart with its sweet phrasing.", "🎶", "https://www.youtube.com/watch?v=GA8PPBn_s_Q"),
    AudioTrack("raga_pilu", "Pilu", "raga", ["sad"], "A light classical raga expressing gentle sorrow.", "Provides a comforting embrace for melancholy.", "🪕", "https://www.youtube.com/watch?v=obhdyY1sPyc"),
    AudioTrack("raga_bhairavi", "Bhairavi", "raga", ["sad"], "The queen of ragas, profound and devotional.", "Offers profound solace and universal compassion.", "🎵", "https://www.youtube.com/watch?v=qTI-prCY0_0"),

    # Sadness - Mantras
    AudioTrack("mantra_lokah", "Lokah Samastah Sukhino Bhavantu", "mantra", ["sad"], "Prayer for universal happiness.", "Shifts focus from personal sorrow to global love.", "🌍", "https://www.youtube.com/watch?v=YjFYaNyfq4Y"),
    AudioTrack("mantra_ramadasa", "Ra Ma Da Sa", "mantra", ["sad"], "Kundalini healing mantra.", "Heals the physical and emotional body.", "✨", "https://www.youtube.com/watch?v=8GkBQJV1NfE"),
    AudioTrack("mantra_bekanze", "Tayata Om Bekanze", "mantra", ["sad"], "Medicine Buddha mantra.", "Dissolves emotional pain and suffering.", "🪷", "https://www.youtube.com/watch?v=01OYwmD4Wxk"),
    AudioTrack("mantra_ganapataye", "Om Gam Ganapataye Namaha", "mantra", ["sad"], "Mantra for removing obstacles.", "Clears the heavy fog of depression.", "🐘", "https://www.youtube.com/watch?v=4ohHLn2APQc"),

    # Happiness - Ragas
    AudioTrack("raga_bilawal", "Bilawal", "raga", ["happy"], "The fundamental major scale of Hindustani music.", "Evokes bright, morning joy and fresh beginnings.", "🌅", "https://www.youtube.com/watch?v=Pk8odDzE-Ps"),
    AudioTrack("raga_des", "Des", "raga", ["happy"], "A cheerful and lively raga.", "Invokes festive and celebratory moods.", "🎶", "https://www.youtube.com/watch?v=GA8PPBn_s_Q"),
    AudioTrack("raga_basant", "Basant", "raga", ["happy"], "The raga of the spring season.", "Fills the heart with blooming joy and hope.", "🌸", "https://www.youtube.com/watch?v=aqRs2NACLW8"),

    # Happiness - Mantras
    AudioTrack("mantra_vasudevaya", "Om Namo Bhagavate Vasudevaya", "mantra", ["happy"], "Mantra of liberation.", "Deepens a sense of joyful surrender.", "🕉️", "https://www.youtube.com/watch?v=Xs1jSuwhRbA"),
    AudioTrack("mantra_mahadev", "Har Har Mahadev", "mantra", ["happy"], "Energetic chant for Lord Shiva.", "Boosts vital energy and triumphant joy.", "🔱", "https://www.youtube.com/watch?v=TrVaKSCUttU"),
    AudioTrack("mantra_anandam", "Aum Anandam Namah", "mantra", ["happy"], "Mantra honoring pure bliss.", "Amplifies internal happiness.", "✨", "https://www.youtube.com/watch?v=J760U9zmPrY"),
    AudioTrack("mantra_krishna", "Hare Krishna Maha Mantra", "mantra", ["happy"], "The great mantra of devotion.", "Induces ecstatic joy and divine love.", "🦚", "https://www.youtube.com/watch?v=Ykg-alEM3ls"),

    # Anger - Ragas
    AudioTrack("raga_ahirbhairav", "Ahir Bhairav", "raga", ["angry"], "A contemplative morning raga.", "Cools fiery emotions and brings introspection.", "🎵", "https://www.youtube.com/watch?v=xEXieNig1IA"),
    AudioTrack("raga_darbarikanada", "Darbari Kanada", "raga", ["angry"], "A majestic, slow-moving late-night raga.", "Deeply pacifying for intense frustration.", "🪕", "https://www.youtube.com/watch?v=yW6_yZfQvA0"),
    AudioTrack("raga_malkauns", "Malkauns", "raga", ["angry"], "A serious, hypnotic pentatonic raga.", "Grounds the energy and stabilizes explosive moods.", "🎶", "https://www.youtube.com/watch?v=rEQVhyrkDDY"),
    AudioTrack("raga_puriyadhanashree", "Puriya Dhanashree", "raga", ["angry"], "A twilight raga of deep emotion.", "Transforms anger into purposeful energy.", "🪕", "https://www.youtube.com/watch?v=bxI-gMlmf-E"),

    # Anger - Mantras
    AudioTrack("mantra_shanti2", "Shanti Mantra", "mantra", ["angry"], "Vedic prayer for peace.", "Extinguishes the flames of wrath.", "🕊️", "https://www.youtube.com/watch?v=UwICbUuxqAI"),
    AudioTrack("mantra_kshama", "Forgiveness Mantra (Kshama Prarthana)", "mantra", ["angry"], "Mantra seeking and granting pardon.", "Releases resentment and heals relationships.", "🙏", "https://www.youtube.com/watch?v=3AwodovEc0k"),
]

# Create dictionaries to quickly access tracks
EMOTION_PRIMARY = {
    "stress":  ["raga_kalyani", "raga_hamsadhwani_stress", "raga_hindolam", "raga_yaman", "mantra_shanti", "mantra_shivaya", "mantra_sohum", "mantra_mrityunjaya"],
    "anxiety": ["raga_abheri", "raga_charukeshi", "raga_bageshri", "raga_kapi", "mantra_gayatri", "mantra_manipadme", "mantra_sohum_breath", "mantra_shreem"],
    "sad":     ["raga_shivaranjani", "raga_desh", "raga_pilu", "raga_bhairavi", "mantra_lokah", "mantra_ramadasa", "mantra_bekanze", "mantra_ganapataye"],
    "happy":   ["raga_bilawal", "raga_hamsadhwani_stress", "raga_des", "raga_basant", "mantra_vasudevaya", "mantra_mahadev", "mantra_anandam", "mantra_krishna"],
    "angry":   ["raga_ahirbhairav", "raga_darbarikanada", "raga_malkauns", "raga_puriyadhanashree", "mantra_shanti2", "mantra_manipadme", "mantra_shanti", "mantra_kshama"],
    "neutral": ["raga_yaman", "mantra_shanti", "raga_hamsadhwani_stress", "mantra_sohum"] # Fallback
}

def get_track(track_id: str) -> AudioTrack:
    for t in CATALOG:
        if t.id == track_id:
            return t
    raise KeyError(f"Track not found: {track_id}")

def get_tracks_for_emotion(emotion: str) -> list[AudioTrack]:
    ids = EMOTION_PRIMARY.get(emotion.lower(), EMOTION_PRIMARY["neutral"])
    return [get_track(i) for i in ids]

def get_catalog_by_category() -> dict:
    grouped = {}
    for t in CATALOG:
        grouped.setdefault(t.category, []).append(t)
    return grouped
