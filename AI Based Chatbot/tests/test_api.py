"""
=============================================================================
ConversaAI — Flask REST API Integration Tests
=============================================================================
Tests all HTTP endpoints: /api/health, /api/conversations, /api/chat,
error handlers (400, 404, 405), CORS, and JSON response contracts.
=============================================================================
"""

import json
import unittest
from unittest.mock import patch
from app import create_app
from app.config import TestingConfig


class TestFlaskAPI(unittest.TestCase):
    """Integration test suite for Flask endpoints."""

    def setUp(self):
        self.app = create_app(TestingConfig)
        self.client = self.app.test_client()

    # -------------------------------------------------------------------------
    # 1. Health Route Tests
    # -------------------------------------------------------------------------
    def test_health_endpoint(self):
        """Test GET /api/health returns 200 with service health stats."""
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertEqual(data.get("status"), "healthy")
        self.assertIn("gemini_service", data)
        self.assertIn("conversations_count", data)

    # -------------------------------------------------------------------------
    # 2. Main HTML View Tests
    # -------------------------------------------------------------------------
    def test_index_route(self):
        """Test GET / returns HTML application view."""
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"ConversaAI", res.data)
        self.assertIn(b"<!DOCTYPE html>", res.data)

    # -------------------------------------------------------------------------
    # 3. Conversation CRUD Routes Tests
    # -------------------------------------------------------------------------
    def test_conversations_crud_lifecycle(self):
        """Test full CRUD lifecycle on /api/conversations endpoints."""
        # 1. List conversations (initially empty)
        res = self.client.get("/api/conversations")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertIn("conversations", data)
        self.assertIsInstance(data.get("conversations"), list)

        # 2. Create conversation
        res = self.client.post(
            "/api/conversations",
            data=json.dumps({"title": "Integration Test Session"}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 201)
        created_data = json.loads(res.data)
        conv_id = created_data["id"]
        self.assertEqual(created_data["title"], "Integration Test Session")

        # 3. Retrieve conversation by ID
        res = self.client.get(f"/api/conversations/{conv_id}")
        self.assertEqual(res.status_code, 200)
        get_data = json.loads(res.data)
        self.assertEqual(get_data["conversation"]["id"], conv_id)

        # 4. Rename conversation (PATCH)
        res = self.client.patch(
            f"/api/conversations/{conv_id}",
            data=json.dumps({"title": "Updated Session Title"}),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        patch_data = json.loads(res.data)
        self.assertEqual(patch_data["conversation"]["title"], "Updated Session Title")

        # 5. Delete conversation
        res = self.client.delete(f"/api/conversations/{conv_id}")
        self.assertEqual(res.status_code, 200)
        del_data = json.loads(res.data)
        self.assertIn("deleted successfully", del_data.get("message", "").lower())

        # 6. Retrieve deleted conversation should return 404
        res = self.client.get(f"/api/conversations/{conv_id}")
        self.assertEqual(res.status_code, 404)

    def test_get_nonexistent_conversation_returns_404(self):
        """Test retrieving a non-existent conversation returns structured 404."""
        res = self.client.get("/api/conversations/non_existent_id_9999")
        self.assertEqual(res.status_code, 404)
        data = json.loads(res.data)
        self.assertIn("error", data)
        self.assertIn("not found", data.get("error", "").lower())

    # -------------------------------------------------------------------------
    # 4. Chat Endpoint Tests
    # -------------------------------------------------------------------------
    @patch("app.services.gemini_service.GeminiService.generate_response")
    def test_chat_endpoint_success(self, mock_generate):
        """Test POST /api/chat with valid payload."""
        mock_generate.return_value = {
            "success": True,
            "text": "Python is an interpreted, high-level programming language.",
            "model_used": "gemini-2.5-flash",
            "driver": "google-genai",
            "error": None,
        }

        payload = {
            "message": "What is Python?",
            "model": "gemini-2.5-flash",
            "temperature": 0.7,
        }
        res = self.client.post(
            "/api/chat",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data.get("success"))
        self.assertEqual(data.get("response"), "Python is an interpreted, high-level programming language.")
        self.assertIn("conversation_id", data)
        self.assertIn("intent", data)
        self.assertIn("topics", data)
        self.assertIn("stats", data)

    def test_chat_endpoint_empty_message_validation(self):
        """Test POST /api/chat returns 400 when message is empty."""
        payload = {"message": "   "}
        res = self.client.post(
            "/api/chat",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(res.status_code, 400)
        data = json.loads(res.data)
        self.assertIn("error", data)

    def test_chat_endpoint_non_json_payload(self):
        """Test POST /api/chat returns 400 when payload is not JSON."""
        res = self.client.post(
            "/api/chat",
            data="plain text body",
            content_type="text/plain",
        )
        self.assertEqual(res.status_code, 400)
        data = json.loads(res.data)
        self.assertIn("error", data)

    # -------------------------------------------------------------------------
    # 5. Global Error Handling Tests
    # -------------------------------------------------------------------------
    def test_global_404_handler(self):
        """Test requesting invalid endpoint returns JSON error format."""
        res = self.client.get("/api/invalid_route_that_does_not_exist")
        self.assertEqual(res.status_code, 404)
        data = json.loads(res.data)
        self.assertIn("error", data)
        self.assertIn("not found", data.get("error", "").lower())

    def test_global_405_method_not_allowed(self):
        """Test sending invalid HTTP method returns JSON 405 error."""
        res = self.client.put("/api/chat")
        self.assertEqual(res.status_code, 405)
        data = json.loads(res.data)
        self.assertIn("error", data)
        self.assertIn("method not allowed", data.get("error", "").lower())


if __name__ == "__main__":
    unittest.main()
