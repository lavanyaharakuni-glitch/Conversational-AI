"""
ConversaAI - Utility and Helper Functions
"""

import re
import uuid
from datetime import datetime, timezone


def generate_id(prefix: str = "") -> str:
    """Generates a URL-safe unique identifier."""
    unique = uuid.uuid4().hex[:12]
    return f"{prefix}{unique}" if prefix else unique


def get_iso_timestamp() -> str:
    """Returns current UTC timestamp in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def estimate_tokens(text: str) -> int:
    """
    Estimates token count for a text string.
    Rule of thumb for English/code: ~4 chars per token or ~1.3 tokens per word.
    """
    if not text:
        return 0
    words = len(text.split())
    char_estimate = len(text) // 4
    word_estimate = int(words * 1.3)
    return max(1, max(char_estimate, word_estimate))


def generate_conversation_title(message: str, max_words: int = 6) -> str:
    """
    Generates a concise, readable title from the initial user prompt.
    """
    if not message:
        return "New Conversation"
    
    # Strip markdown symbols and excess whitespace
    clean = re.sub(r"[#*`_~\[\]()>\n\r]+", " ", message).strip()
    words = clean.split()
    if not words:
        return "New Conversation"
    
    title = " ".join(words[:max_words])
    if len(words) > max_words or len(clean) > 40:
        title = title[:40].rstrip() + "..."
    return title.capitalize()


def sanitize_input(text: str) -> str:
    """
    Sanitizes raw text input by stripping null bytes and carriage returns
    while preserving standard whitespace and unicode.
    """
    if not isinstance(text, str):
        return ""
    # Strip null characters
    sanitized = text.replace("\x00", "")
    # Normalize line endings
    sanitized = sanitized.replace("\r\n", "\n").replace("\r", "\n")
    return sanitized.strip()
