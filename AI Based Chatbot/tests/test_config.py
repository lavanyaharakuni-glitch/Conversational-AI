"""
=============================================================================
ConversaAI — Configuration System Unit Tests
=============================================================================
Tests configuration classes, environment variable bindings, and factory helper.
=============================================================================
"""

import os
import unittest
from app.config import (
    BaseConfig,
    DevelopmentConfig,
    ProductionConfig,
    TestingConfig,
    get_config,
)


class TestConfig(unittest.TestCase):
    """Test suite for the config module."""

    def test_base_config_defaults(self):
        """Test default values defined on BaseConfig."""
        self.assertEqual(BaseConfig.PORT, 5000)
        self.assertEqual(BaseConfig.HOST, "0.0.0.0")
        self.assertEqual(BaseConfig.GEMINI_DEFAULT_MODEL, "gemini-2.5-flash")
        self.assertIsInstance(BaseConfig.ALLOWED_EXTENSIONS, set)
        self.assertIn("py", BaseConfig.ALLOWED_EXTENSIONS)
        self.assertIn("txt", BaseConfig.ALLOWED_EXTENSIONS)

    def test_development_config(self):
        """Test DevelopmentConfig overrides."""
        self.assertTrue(DevelopmentConfig.DEBUG)
        self.assertFalse(DevelopmentConfig.TESTING)

    def test_testing_config(self):
        """Test TestingConfig overrides."""
        self.assertTrue(TestingConfig.TESTING)
        self.assertFalse(TestingConfig.DEBUG)

    def test_production_config(self):
        """Test ProductionConfig overrides."""
        self.assertFalse(ProductionConfig.DEBUG)
        self.assertFalse(ProductionConfig.TESTING)

    def test_get_config_factory(self):
        """Test get_config resolver with environment and explicit inputs."""
        self.assertEqual(get_config("testing"), TestingConfig)
        self.assertEqual(get_config("production"), ProductionConfig)
        self.assertEqual(get_config("development"), DevelopmentConfig)
        self.assertEqual(get_config("unknown"), DevelopmentConfig)


if __name__ == "__main__":
    unittest.main()
