"""
=============================================================================
ConversaAI — NLP Pipeline Unit Tests
=============================================================================
Tests text normalization, intent classification, topic extraction,
and unified pipeline processing.
=============================================================================
"""

import unittest
from app.services.nlp_service import NLPService


class TestNLPService(unittest.TestCase):
    """Test suite for the NLPService engine."""

    def setUp(self):
        self.nlp = NLPService()

    # -------------------------------------------------------------------------
    # 1. Text Normalization Tests
    # -------------------------------------------------------------------------
    def test_normalize_text_standard(self):
        """Test whitespace collapsing and standard string cleaning."""
        raw = "   Hello    World!   This is a   test.  "
        expected = "Hello World! This is a test."
        self.assertEqual(self.nlp.normalize_text(raw), expected)

    def test_normalize_text_tabs_newlines(self):
        """Test removal of irregular tabs and multi-line breaks."""
        raw = "Line 1\r\n\tLine 2\f\r   Line 3\n\nLine 4"
        normalized = self.nlp.normalize_text(raw)
        self.assertIn("Line 1", normalized)
        self.assertIn("Line 2", normalized)
        self.assertNotIn("\r", normalized)
        self.assertNotIn("\f", normalized)

    def test_normalize_text_empty_and_none(self):
        """Test handling of None, empty strings, and whitespace-only strings."""
        self.assertEqual(self.nlp.normalize_text(""), "")
        self.assertEqual(self.nlp.normalize_text(None), "")
        self.assertEqual(self.nlp.normalize_text("     "), "")

    def test_normalize_text_unicode_control(self):
        """Test strip of non-printable control characters."""
        raw = "Hello\x00\x07World\x1f"
        self.assertEqual(self.nlp.normalize_text(raw), "HelloWorld")

    # -------------------------------------------------------------------------
    # 2. Intent Detection Tests
    # -------------------------------------------------------------------------
    def test_detect_intent_greeting(self):
        """Test greeting intent detection."""
        queries = ["Hello!", "Hi there", "Good morning", "Hey ConversaAI"]
        for q in queries:
            res = self.nlp.detect_intent(q)
            self.assertEqual(res["intent"], "greeting", f"Failed on query '{q}'")
            self.assertGreater(res["confidence"], 0.8)

    def test_detect_intent_farewell(self):
        """Test farewell intent detection."""
        queries = ["Goodbye!", "See you later", "Bye bye", "Have a good day"]
        for q in queries:
            res = self.nlp.detect_intent(q)
            self.assertEqual(res["intent"], "farewell", f"Failed on query '{q}'")

    def test_detect_intent_coding_question(self):
        """Test coding question intent detection."""
        queries = [
            "Write a Python function to sort a dictionary",
            "Can you write a script to scrape data?",
            "Fix this bug in my JavaScript code snippet",
            "How do I implement binary search in Python?",
        ]
        for q in queries:
            res = self.nlp.detect_intent(q)
            self.assertEqual(res["intent"], "coding_question", f"Failed on query '{q}'")

    def test_detect_intent_technical_question(self):
        """Test technical architecture / systems intent detection."""
        queries = [
            "Explain how Kubernetes pod scheduling and microservices architecture works",
            "What is the system design of an event-driven architecture?",
            "Explain how the Transformer attention mechanism operates",
        ]
        for q in queries:
            res = self.nlp.detect_intent(q)
            self.assertEqual(res["intent"], "technical_question", f"Failed on query '{q}'")

    def test_detect_intent_question(self):
        """Test general question intent detection."""
        queries = [
            "What is the capital of France?",
            "Why is the sky blue?",
            "How many continents are there in the world?",
        ]
        for q in queries:
            res = self.nlp.detect_intent(q)
            self.assertEqual(res["intent"], "question", f"Failed on query '{q}'")

    def test_detect_intent_empty(self):
        """Test empty input intent detection."""
        res = self.nlp.detect_intent("")
        self.assertEqual(res["intent"], "unknown")
        self.assertEqual(res["confidence"], 0.0)

    # -------------------------------------------------------------------------
    # 3. Topic Extraction Tests
    # -------------------------------------------------------------------------
    def test_extract_topics_tech_keywords(self):
        """Test extraction of recognized domain topics."""
        text = "I am building a React frontend with a Python Flask REST API and Docker container on AWS."
        topics = self.nlp.extract_topics(text)
        self.assertIn("Python", topics)
        self.assertIn("Web Development", topics)
        self.assertIn("Cloud & DevOps", topics)

    def test_extract_topics_ai(self):
        """Test AI and Machine Learning topic recognition."""
        text = "How do neural network LLM models generate embeddings with PyTorch?"
        topics = self.nlp.extract_topics(text)
        self.assertIn("AI & Machine Learning", topics)

    def test_extract_topics_database(self):
        """Test database topics."""
        text = "Write an optimized PostgreSQL SQL query with an indexed JOIN."
        topics = self.nlp.extract_topics(text)
        self.assertIn("Databases", topics)

    def test_extract_topics_fallback(self):
        """Test fallback when no domain keywords match."""
        text = "The weather is lovely outside today."
        topics = self.nlp.extract_topics(text)
        self.assertIn("General", topics)

    # -------------------------------------------------------------------------
    # 4. Pipeline Process() Tests
    # -------------------------------------------------------------------------
    def test_pipeline_process_output_contract(self):
        """Test complete process() method outputs all required schema fields."""
        query = "Explain how to build a REST API in Python using Flask."
        result = self.nlp.process(query)

        self.assertIsInstance(result, dict)
        self.assertIn("normalized_text", result)
        self.assertIn("intent", result)
        self.assertIn("confidence", result)
        self.assertIn("topics", result)
        self.assertIn("word_count", result)
        self.assertIn("char_count", result)
        self.assertIn("is_code_related", result)

        self.assertEqual(result["normalized_text"], query)
        self.assertIn("Python", result["topics"])
        self.assertGreater(result["word_count"], 0)
        self.assertGreater(result["char_count"], 0)


if __name__ == "__main__":
    unittest.main()
