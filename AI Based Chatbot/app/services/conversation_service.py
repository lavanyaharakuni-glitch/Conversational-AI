"""
ConversaAI - Conversation Service
=================================
Manages multi-turn conversation memory and session state.
Designed with clean abstraction so backing stores (such as Redis or PostgreSQL)
can be swapped in seamlessly.
"""

from typing import Dict, List, Optional, Any
from app.utils.helpers import generate_id, get_iso_timestamp, estimate_tokens, generate_conversation_title


class ConversationService:
    """
    In-memory session and conversation store.
    """

    def __init__(self):
        # In-memory dictionary: conversation_id -> conversation object
        self._conversations: Dict[str, Dict[str, Any]] = {}

    def create_conversation(self, title: Optional[str] = None, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """Creates a new conversation session."""
        conv_id = conversation_id or generate_id("conv_")
        now = get_iso_timestamp()

        conv = {
            "id": conv_id,
            "title": title or "New Conversation",
            "created_at": now,
            "updated_at": now,
            "messages": [],
            "metadata": {
                "detected_intents": [],
                "detected_topics": set(),
            }
        }
        self._conversations[conv_id] = conv
        return conv

    def get_or_create_conversation(self, conversation_id: Optional[str] = None) -> Dict[str, Any]:
        """Gets existing conversation or initializes a new one."""
        if conversation_id and conversation_id in self._conversations:
            return self._conversations[conversation_id]
        return self.create_conversation(conversation_id=conversation_id)

    def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves a conversation by ID."""
        return self._conversations.get(conversation_id)

    def list_conversations(self) -> List[Dict[str, Any]]:
        """
        Lists all conversations sorted by most recently updated.
        Returns lightweight summaries without full message payloads.
        """
        summaries = []
        for conv in self._conversations.values():
            summaries.append({
                "id": conv["id"],
                "title": conv["title"],
                "created_at": conv["created_at"],
                "updated_at": conv["updated_at"],
                "message_count": len(conv["messages"]),
                "last_message": conv["messages"][-1]["text"] if conv["messages"] else "",
            })
        
        # Sort descending by updated_at
        summaries.sort(key=lambda x: x["updated_at"], reverse=True)
        return summaries

    def add_message(
        self,
        conversation_id: str,
        role: str,
        text: str,
        intent: Optional[str] = None,
        topics: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Appends a message to the conversation and updates conversation metadata.
        """
        conv = self.get_or_create_conversation(conversation_id)
        msg_id = generate_id("msg_")
        now = get_iso_timestamp()

        message = {
            "id": msg_id,
            "role": role,  # 'user' or 'model' / 'assistant'
            "text": text,
            "timestamp": now,
            "intent": intent,
            "topics": topics or [],
            "estimated_tokens": estimate_tokens(text),
        }

        conv["messages"].append(message)
        conv["updated_at"] = now

        # Update metadata
        if intent:
            conv["metadata"]["detected_intents"].append(intent)
        if topics:
            for t in topics:
                conv["metadata"]["detected_topics"].add(t)

        # Auto-generate title if this is the first user message and title is default
        if role == "user" and (conv["title"] == "New Conversation" or len(conv["messages"]) == 1):
            conv["title"] = generate_conversation_title(text)

        return message

    def get_formatted_history_for_gemini(
        self,
        conversation_id: str,
        max_turns: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Formats prior turns for Google GenAI SDK.
        Gemini SDK expects messages in format:
        [
            {"role": "user", "parts": ["..."]},
            {"role": "model", "parts": ["..."]}
        ]
        or types.Content(role=..., parts=[types.Part.from_text(...)])
        """
        conv = self.get_conversation(conversation_id)
        if not conv or not conv["messages"]:
            return []

        # Exclude the very last message if it's the current user message being processed
        messages = conv["messages"]
        # Limit to the last N turns (each turn has 2 messages: user + assistant)
        max_messages = max_turns * 2
        history_slice = messages[-max_messages:] if len(messages) > max_messages else messages

        formatted_history = []
        for msg in history_slice:
            role = "user" if msg["role"] == "user" else "model"
            formatted_history.append({
                "role": role,
                "text": msg["text"]
            })

        return formatted_history

    def rename_conversation(self, conversation_id: str, new_title: str) -> Optional[Dict[str, Any]]:
        """Renames a conversation."""
        conv = self.get_conversation(conversation_id)
        if not conv:
            return None
        conv["title"] = new_title.strip()
        conv["updated_at"] = get_iso_timestamp()
        return conv

    def delete_conversation(self, conversation_id: str) -> bool:
        """Deletes a conversation."""
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            return True
        return False

    def clear_messages(self, conversation_id: str) -> bool:
        """Clears all messages in a conversation while keeping the session."""
        conv = self.get_conversation(conversation_id)
        if not conv:
            return False
        conv["messages"] = []
        conv["updated_at"] = get_iso_timestamp()
        conv["metadata"]["detected_intents"] = []
        conv["metadata"]["detected_topics"] = set()
        return True

    def get_stats(self, conversation_id: str) -> Dict[str, Any]:
        """Calculates statistics for the conversation context panel."""
        conv = self.get_conversation(conversation_id)
        if not conv:
            return {
                "total_messages": 0,
                "user_messages": 0,
                "ai_messages": 0,
                "total_words": 0,
                "estimated_tokens": 0,
                "latest_intent": "unknown",
                "topics": [],
            }

        messages = conv["messages"]
        user_msgs = [m for m in messages if m["role"] == "user"]
        ai_msgs = [m for m in messages if m["role"] != "user"]

        total_words = sum(len(m["text"].split()) for m in messages)
        estimated_tokens = sum(m.get("estimated_tokens", 0) for m in messages)

        latest_intent = "unknown"
        for m in reversed(messages):
            if m.get("intent"):
                latest_intent = m["intent"]
                break

        return {
            "total_messages": len(messages),
            "user_messages": len(user_msgs),
            "ai_messages": len(ai_msgs),
            "total_words": total_words,
            "estimated_tokens": estimated_tokens,
            "latest_intent": latest_intent,
            "topics": list(conv["metadata"].get("detected_topics", set())),
        }


# Singleton instance
conversation_service = ConversationService()
