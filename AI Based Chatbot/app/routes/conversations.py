"""
ConversaAI - Conversations Route Blueprint
==========================================
Provides full CRUD REST API for conversations and conversation history.
"""

import logging
from flask import Blueprint, request, jsonify
from app.models.chat_models import (
    ConversationCreateRequest,
    ConversationRenameRequest,
    PYDANTIC_AVAILABLE,
)
from app.services.conversation_service import conversation_service

logger = logging.getLogger(__name__)

conversations_bp = Blueprint("conversations", __name__)


@conversations_bp.route("/api/conversations", methods=["GET"])
def list_conversations():
    """Returns list of all active conversations."""
    conversations = conversation_service.list_conversations()
    return jsonify({
        "conversations": conversations,
        "count": len(conversations)
    }), 200


@conversations_bp.route("/api/conversations", methods=["POST"])
def create_conversation():
    """Initializes a new conversation session."""
    payload = request.get_json(silent=True) or {}
    title = None

    try:
        if PYDANTIC_AVAILABLE:
            req = ConversationCreateRequest(**payload)
            title = req.title
        else:
            req = ConversationCreateRequest(**payload)
            title = req.model_dump().get("title")
    except Exception as exc:
        return jsonify({"error": f"Invalid payload: {exc}"}), 400

    conv = conversation_service.create_conversation(title=title)
    return jsonify(conv), 201


@conversations_bp.route("/api/conversations/<conversation_id>", methods=["GET"])
def get_conversation(conversation_id: str):
    """Retrieves full conversation history and statistics."""
    conv = conversation_service.get_conversation(conversation_id)
    if not conv:
        return jsonify({"error": f"Conversation '{conversation_id}' not found."}), 404

    stats = conversation_service.get_stats(conversation_id)
    return jsonify({
        "conversation": conv,
        "stats": stats
    }), 200


@conversations_bp.route("/api/conversations/<conversation_id>", methods=["PUT", "PATCH"])
def rename_conversation(conversation_id: str):
    """Renames an existing conversation."""
    payload = request.get_json(silent=True)
    if not payload or not isinstance(payload, dict):
        return jsonify({"error": "JSON body with 'title' is required."}), 400

    try:
        if PYDANTIC_AVAILABLE:
            req = ConversationRenameRequest(**payload)
            new_title = req.title
        else:
            req = ConversationRenameRequest(**payload)
            new_title = req.model_dump()["title"]
    except Exception as exc:
        return jsonify({"error": f"Invalid title: {exc}"}), 400

    conv = conversation_service.rename_conversation(conversation_id, new_title)
    if not conv:
        return jsonify({"error": f"Conversation '{conversation_id}' not found."}), 404

    return jsonify({
        "message": "Conversation renamed successfully.",
        "conversation": conv
    }), 200


@conversations_bp.route("/api/conversations/<conversation_id>", methods=["DELETE"])
def delete_conversation(conversation_id: str):
    """Deletes a conversation by ID."""
    success = conversation_service.delete_conversation(conversation_id)
    if not success:
        return jsonify({"error": f"Conversation '{conversation_id}' not found."}), 404

    return jsonify({"message": "Conversation deleted successfully."}), 200


@conversations_bp.route("/api/conversations/<conversation_id>/messages", methods=["DELETE"])
def clear_conversation_messages(conversation_id: str):
    """Clears all messages from a conversation while retaining the session."""
    success = conversation_service.clear_messages(conversation_id)
    if not success:
        return jsonify({"error": f"Conversation '{conversation_id}' not found."}), 404

    return jsonify({"message": "Conversation messages cleared."}), 200
