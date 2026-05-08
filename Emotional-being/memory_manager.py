"""
memory_manager.py — Persistent Conversational Memory
Uses SQLite to store user interactions, emotional states, and recommendations.
Enables long-term personalization and emotional trend tracking.
"""

import sqlite3
import json
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("MemoryManager")

DB_PATH = "vedika_memory.db"

class MemoryManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the SQLite database schema."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Table for conversation logs
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        user_message TEXT,
                        assistant_response TEXT,
                        emotion TEXT,
                        confidence REAL,
                        suggested_track_id TEXT,
                        metadata TEXT
                    )
                """)
                conn.commit()
            logger.info("Memory database initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    def save_interaction(self, user_msg, assistant_msg, emotion, confidence, track_id, metadata=None):
        """Saves a single interaction turn to the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                meta_json = json.dumps(metadata) if metadata else "{}"
                cursor.execute("""
                    INSERT INTO conversations 
                    (user_message, assistant_response, emotion, confidence, suggested_track_id, metadata)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (user_msg, assistant_msg, emotion, confidence, track_id, meta_json))
                conn.commit()
            logger.info("Interaction saved to memory.")
        except Exception as e:
            logger.error(f"Error saving interaction: {e}")

    def get_recent_history(self, limit=10):
        """Retrieves the last N interactions for context injection."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT user_message, assistant_response, emotion 
                    FROM conversations 
                    ORDER BY timestamp DESC LIMIT ?
                """, (limit,))
                rows = cursor.fetchall()
                # Reverse to get chronological order
                return [dict(row) for row in reversed(rows)]
        except Exception as e:
            logger.error(f"Error retrieving history: {e}")
            return []

    def get_mood_trends(self, limit=20):
        """Retrieves emotional trends for personalization."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT emotion, COUNT(emotion) as count 
                    FROM conversations 
                    GROUP BY emotion 
                    ORDER BY count DESC
                """)
                return dict(cursor.fetchall())
        except Exception as e:
            logger.error(f"Error getting mood trends: {e}")
            return {}

    def get_last_emotion(self):
        """Gets the emotion from the very last interaction."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT emotion FROM conversations ORDER BY timestamp DESC LIMIT 1")
                res = cursor.fetchone()
                return res[0] if res else "neutral"
        except Exception as e:
            logger.error(f"Error getting last emotion: {e}")
            return "neutral"

# Singleton instance
memory = MemoryManager()

def save_turn(user_text, assistant_text, emotion_data):
    """Convenience function to save a turn from the app."""
    memory.save_interaction(
        user_msg=user_text,
        assistant_msg=assistant_text,
        emotion=emotion_data.get("emotion", "neutral"),
        confidence=emotion_data.get("confidence", 0.0),
        track_id=emotion_data.get("suggested_track_id", ""),
        metadata=emotion_data
    )

def get_context_for_llm(limit=5):
    """Formats recent history for LLM prompt injection."""
    history = memory.get_recent_history(limit)
    if not history:
        return ""
    
    context = "\n--- RECENT MEMORY ---\n"
    for h in history:
        context += f"User ({h['emotion']}): {h['user_message']}\n"
        context += f"Vedika: {h['assistant_response']}\n"
    return context
