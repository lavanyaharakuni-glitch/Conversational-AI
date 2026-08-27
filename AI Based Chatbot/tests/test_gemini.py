"""
=============================================================================
ConversaAI — Gemini API Service Unit Tests
=============================================================================
Tests model alias resolution, configuration detection, and response generation.
=============================================================================
"""

import unittest
from unittest.mock import patch
from app.services.gemini_service import GeminiService


class TestGeminiService(unittest.TestCase):
    """Test suite for the GeminiService multi-tier engine."""

    def setUp(self):
        self.gemini = GeminiService()

    def test_model_alias_resolution(self):
        """Test standardizing user and UI model strings to canonical Gemini names."""
        self.assertEqual(self.gemini.resolve_model_name("gemini-2.5-flash"), "gemini-2.5-flash")
        self.assertEqual(self.gemini.resolve_model_name("gemini-1.5-flash"), "gemini-1.5-flash")
        self.assertEqual(self.gemini.resolve_model_name("gemini-1.5-pro"), "gemini-1.5-pro")
        self.assertEqual(self.gemini.resolve_model_name("gemini-pro"), "gemini-1.5-pro")
        self.assertEqual(self.gemini.resolve_model_name("flash"), "gemini-2.5-flash")
        self.assertEqual(self.gemini.resolve_model_name("unknown-model"), "unknown-model")

    def test_is_configured_logic(self):
        """Test configuration detection based on environment API key."""
        with patch.object(self.gemini, "_get_api_key", return_value="valid_api_key"):
            self.assertTrue(self.gemini.is_configured())

        with patch.object(self.gemini, "_get_api_key", return_value=""):
            self.assertFalse(self.gemini.is_configured())

    @patch.object(GeminiService, "_call_rest_api")
    def test_generate_response_success(self, mock_rest):
        """Test complete generation flow returning standardized dictionary contract."""
        mock_rest.return_value = {
            "success": True,
            "text": "This is a simulated AI response from Gemini.",
            "model_used": "gemini-2.5-flash",
            "driver": "rest-api-urllib",
            "error": None,
        }

        with patch.object(self.gemini, "_get_api_key", return_value="valid_test_key"):
            with patch.object(self.gemini, "get_client", return_value=None):
                with patch("app.services.gemini_service.LEGACY_GENAI_AVAILABLE", False):
                    result = self.gemini.generate_response(
                        prompt="Explain BigQuery partitioning",
                        model_name="gemini-2.5-flash",
                        temperature=0.7,
                    )
                    self.assertTrue(result["success"])
                    self.assertEqual(result["text"], "This is a simulated AI response from Gemini.")
                    self.assertEqual(result["model_used"], "gemini-2.5-flash")
                    self.assertIsNone(result["error"])

    def test_generate_response_missing_api_key(self):
        """Test clean error response when API key is missing."""
        with patch.object(self.gemini, "_get_api_key", return_value=""):
            result = self.gemini.generate_response("Hello")
            self.assertFalse(result["success"])
            self.assertIn("API key is not configured", result["error"])


if __name__ == "__main__":
    unittest.main()
