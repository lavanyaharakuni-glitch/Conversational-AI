"""
ConversaAI - Application Configuration
======================================
Defines environment-specific settings for Flask application, Gemini API,
CORS policies, session security, and logging.
"""

import os
from dotenv import load_dotenv

# Ensure environment variables are loaded
load_dotenv()


class BaseConfig:
    """Base configuration settings shared across all environments."""
    SECRET_KEY = os.getenv("SECRET_KEY", "conversa-ai-default-secret-key-12345")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max payload
    
    # Gemini API Settings
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    
    # Default Server Settings
    FLASK_PORT = int(os.getenv("FLASK_PORT", 5000))
    FLASK_HOST = os.getenv("FLASK_HOST", "0.0.0.0")


class DevelopmentConfig(BaseConfig):
    """Development environment configuration."""
    DEBUG = True
    TESTING = False
    LOG_LEVEL = "DEBUG"


class ProductionConfig(BaseConfig):
    """Production environment configuration."""
    DEBUG = False
    TESTING = False
    LOG_LEVEL = "INFO"


class TestingConfig(BaseConfig):
    """Testing environment configuration."""
    DEBUG = False
    TESTING = True
    LOG_LEVEL = "WARNING"
    SECRET_KEY = "test-secret-key"


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(env_name: str = None):
    """Retrieves the configuration class based on FLASK_ENV or argument."""
    if not env_name:
        env_name = os.getenv("FLASK_ENV", "development").lower()
    return config_map.get(env_name, DevelopmentConfig)
