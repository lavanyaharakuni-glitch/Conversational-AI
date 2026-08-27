"""
ConversaAI - Health Route Blueprint
===================================
Provides GET /api/health to inspect server status and Gemini connectivity.
"""

import os
from flask import Blueprint, jsonify
from app.services.gemini_service import gemini_service

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health():
    """
    Health check endpoint.
    Verifies backend status and Gemini API configuration.
    """
    api_key_configured = gemini_service.is_configured()
    default_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    return jsonify({
        "status": "healthy",
        "app": "ConversaAI",
        "gemini": "connected" if api_key_configured else "not_configured",
        "api_key_configured": api_key_configured,
        "default_model": default_model,
        "version": "1.0.0"
    }), 200
