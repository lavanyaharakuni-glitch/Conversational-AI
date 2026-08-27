"""
ConversaAI - Chat Route Blueprint
=================================
Handles POST /api/chat requests:
1. Request payload validation
2. NLP preprocessing (Normalization, Intent, Topic extraction)
3. Conversation context retrieval
4. Gemini model invocation
5. State persistence & response serialization
"""

import logging
from flask import Blueprint, request, jsonify
from app.models.chat_models import ChatRequest, PYDANTIC_AVAILABLE
from app.services.nlp_service import nlp_service
from app.services.gemini_service import gemini_service
from app.services.conversation_service import conversation_service

logger = logging.getLogger(__name__)

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/api/chat", methods=["POST"])
def chat():
    """
    Main Conversational Chat Endpoint.

    Expected JSON Body:
        {
            "message": "Explain how RAG works with vector databases",
            "conversation_id": "conv_12345" (optional),
            "model": "gemini-1.5-flash" (optional),
            "temperature": 0.7 (optional)
        }
    """
    # 1. Parse JSON body
    payload = request.get_json(silent=True)
    if not payload or not isinstance(payload, dict):
        return jsonify({
            "error": "Invalid request. Please provide a JSON object with a 'message' field.",
            "code": "INVALID_JSON"
        }), 400

    # 2. Validate using ChatRequest
    try:
        if PYDANTIC_AVAILABLE:
            req_model = ChatRequest(**payload)
            message_text = req_model.message
            conv_id = req_model.conversation_id
            requested_model = req_model.model
            temperature = req_model.temperature
        else:
            req_model = ChatRequest(**payload)
            data_dict = req_model.model_dump()
            message_text = data_dict["message"]
            conv_id = data_dict["conversation_id"]
            requested_model = data_dict["model"]
            temperature = data_dict["temperature"]
    except Exception as val_err:
        return jsonify({
            "error": f"Validation error: {str(val_err)}",
            "code": "VALIDATION_FAILED"
        }), 400

    # 3. NLP Processing Pipeline
    nlp_result = nlp_service.process(message_text)
    normalized_message = nlp_result["normalized_text"]
    detected_intent = nlp_result["intent"]
    detected_topics = nlp_result["topics"]
    confidence = nlp_result["confidence"]

    # 4. Conversation Session & History Management
    conv = conversation_service.get_or_create_conversation(conv_id)
    active_conv_id = conv["id"]

    # Get formatted history for Gemini context (prior turns before this message)
    history = conversation_service.get_formatted_history_for_gemini(active_conv_id, max_turns=10)

    # 5. Invoke Gemini API
    ai_result = gemini_service.generate_response(
        prompt=normalized_message,
        history=history,
        nlp_context=nlp_result,
        model_name=requested_model,
        temperature=temperature or 0.7,
    )

    ai_text = ai_result["text"]
    model_used = ai_result["model_used"]

    # 6. Save User & AI messages to Conversation Memory
    conversation_service.add_message(
        conversation_id=active_conv_id,
        role="user",
        text=normalized_message,
        intent=detected_intent,
        topics=detected_topics,
    )

    conversation_service.add_message(
        conversation_id=active_conv_id,
        role="model",
        text=ai_text,
        intent=None,
        topics=detected_topics,
    )

    # 7. Compute updated conversation stats for the Context Panel
    stats = conversation_service.get_stats(active_conv_id)

    # 8. Return structured response
    return jsonify({
        "response": ai_text,
        "conversation_id": active_conv_id,
        "intent": detected_intent,
        "topics": detected_topics,
        "confidence": confidence,
        "stats": stats,
        "model": model_used,
        "success": ai_result["success"],
        "error": ai_result.get("error") if not ai_result["success"] else None,
    }), 200
