"""
=============================================================================
ConversaAI — Conversation Service Unit Tests
=============================================================================
Tests conversation session management, message history, statistics,
context formatting for Gemini API, and session lifecycle.
=============================================================================
"""

import unittest
from app.services.conversation_service import ConversationService


class TestConversationService(unittest.TestCase):
    """Test suite for ConversationService session store."""

    def setUp(self):
        self.service = ConversationService()

    def test_create_and_get_conversation(self):
        """Test creating a new session and retrieving it by ID."""
        conv = self.service.create_conversation("Project Brainstorming")
        self.assertIsNotNone(conv)
        self.assertIn("id", conv)
        self.assertEqual(conv["title"], "Project Brainstorming")
        self.assertEqual(len(conv["messages"]), 0)

        retrieved = self.service.get_conversation(conv["id"])
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved["id"], conv["id"])
        self.assertEqual(retrieved["title"], "Project Brainstorming")

    def test_get_or_create_conversation(self):
        """Test get_or_create creates when missing and retrieves when existing."""
        conv_id = "test_custom_id_123"
        conv = self.service.get_or_create_conversation(conv_id)
        self.assertEqual(conv["id"], conv_id)

        # Second call should return the exact same object
        conv2 = self.service.get_or_create_conversation(conv_id)
        self.assertEqual(conv2["id"], conv_id)

    def test_add_messages_and_auto_title(self):
        """Test adding messages and automatic title derivation from initial user message."""
        conv = self.service.create_conversation()  # default title: "New Conversation"

        # Add first user message
        msg1 = self.service.add_message(
            conv["id"],
            role="user",
            text="How do I deploy a Flask application with Gunicorn and Nginx?",
        )
        self.assertEqual(msg1["role"], "user")
        self.assertIn("deploy a Flask application", msg1["text"])

        # Title should be auto-updated from the first user prompt
        updated_conv = self.service.get_conversation(conv["id"])
        self.assertNotEqual(updated_conv["title"], "New Conversation")
        self.assertIn("deploy", updated_conv["title"].lower())

        # Add assistant response
        msg2 = self.service.add_message(
            conv["id"],
            role="model",
            text="Here is how you configure Gunicorn systemd service...",
        )
        self.assertEqual(msg2["role"], "model")
        self.assertEqual(len(updated_conv["messages"]), 2)

    def test_get_formatted_history_for_gemini(self):
        """Test multi-turn context formatting formatted for Gemini contents payload."""
        conv = self.service.create_conversation("Testing Context")
        self.service.add_message(conv["id"], "user", "Hello Gemini")
        self.service.add_message(conv["id"], "model", "Hello! How can I help you today?")
        self.service.add_message(conv["id"], "user", "Tell me about Python generators.")

        history = self.service.get_formatted_history_for_gemini(conv["id"], max_turns=10)
        self.assertEqual(len(history), 3)

        # Verify role mapping
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[0]["text"], "Hello Gemini")

        self.assertEqual(history[1]["role"], "model")
        self.assertEqual(history[1]["text"], "Hello! How can I help you today?")

        self.assertEqual(history[2]["role"], "user")
        self.assertEqual(history[2]["text"], "Tell me about Python generators.")

    def test_get_formatted_history_max_turns_window(self):
        """Test sliding window limitation on context history."""
        conv = self.service.create_conversation("Windowing Test")
        for i in range(10):
            self.service.add_message(conv["id"], "user", f"User question {i}")
            self.service.add_message(conv["id"], "model", f"AI answer {i}")

        # Total 20 messages. Limit max_turns to 4 (8 messages)
        history = self.service.get_formatted_history_for_gemini(conv["id"], max_turns=4)
        self.assertLessEqual(len(history), 8)
        self.assertEqual(history[-1]["text"], "AI answer 9")

    def test_get_stats_calculation(self):
        """Test telemetry statistics extraction."""
        conv = self.service.create_conversation("Stats Test")
        self.service.add_message(conv["id"], "user", "Explain Docker containerization")
        self.service.add_message(conv["id"], "model", "Docker allows lightweight process isolation...")

        stats = self.service.get_stats(conv["id"])
        self.assertEqual(stats["total_messages"], 2)
        self.assertEqual(stats["user_messages"], 1)
        self.assertEqual(stats["ai_messages"], 1)
        self.assertGreater(stats["estimated_tokens"], 0)

    def test_update_title(self):
        """Test manual rename of conversation."""
        conv = self.service.create_conversation("Old Title")
        success = self.service.update_title(conv["id"], "Brand New Title")
        self.assertTrue(success)

        updated = self.service.get_conversation(conv["id"])
        self.assertEqual(updated["title"], "Brand New Title")

    def test_delete_conversation(self):
        """Test deleting a conversation from memory."""
        conv = self.service.create_conversation("To Be Deleted")
        conv_id = conv["id"]
        self.assertIsNotNone(self.service.get_conversation(conv_id))

        deleted = self.service.delete_conversation(conv_id)
        self.assertTrue(deleted)
        self.assertIsNone(self.service.get_conversation(conv_id))

    def test_list_conversations_sorted_by_recency(self):
        """Test listing conversations ordered by last update."""
        c1 = self.service.create_conversation("Session 1")
        c2 = self.service.create_conversation("Session 2")
        c3 = self.service.create_conversation("Session 3")

        # Add message to c1 to make it most recently updated
        self.service.add_message(c1["id"], "user", "New ping on session 1")

        all_convs = self.service.list_conversations()
        self.assertEqual(len(all_convs), 3)
        self.assertEqual(all_convs[0]["id"], c1["id"])


if __name__ == "__main__":
    unittest.main()
