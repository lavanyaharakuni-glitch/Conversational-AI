"""
ConversaAI - Data Models and Validation
=======================================
Request payload schemas and data validation using Pydantic (v1/v2)
with standard Python fallback if Pydantic is not installed.
"""

from typing import Optional, Dict, Any

try:
    from pydantic import BaseModel, Field, field_validator
    PYDANTIC_AVAILABLE = True
    PYDANTIC_V2 = True
except ImportError:
    try:
        from pydantic import BaseModel, Field, validator as field_validator
        PYDANTIC_AVAILABLE = True
        PYDANTIC_V2 = False
    except ImportError:
        PYDANTIC_AVAILABLE = False
        PYDANTIC_V2 = False


if PYDANTIC_AVAILABLE:
    class ChatRequest(BaseModel):
        message: str = Field(..., min_length=1, max_length=8000, description="User message content")
        conversation_id: Optional[str] = Field(None, description="Optional conversation identifier")
        model: Optional[str] = Field(None, description="Requested Gemini model name")
        temperature: Optional[float] = Field(0.7, ge=0.0, le=2.0, description="Sampling temperature")

        if PYDANTIC_V2:
            @field_validator("message")
            @classmethod
            def validate_message(cls, v: str) -> str:
                if not v or not v.strip():
                    raise ValueError("Message cannot be empty or only whitespace.")
                return v.strip()
        else:
            @field_validator("message")
            def validate_message(cls, v: str) -> str:
                if not v or not v.strip():
                    raise ValueError("Message cannot be empty or only whitespace.")
                return v.strip()

        def get_dict(self) -> Dict[str, Any]:
            if hasattr(self, "model_dump"):
                return self.model_dump()
            return self.dict()

    class ConversationCreateRequest(BaseModel):
        title: Optional[str] = Field(None, max_length=120, description="Initial conversation title")

        def get_dict(self) -> Dict[str, Any]:
            if hasattr(self, "model_dump"):
                return self.model_dump()
            return self.dict()

    class ConversationRenameRequest(BaseModel):
        title: str = Field(..., min_length=1, max_length=120, description="New conversation title")

        if PYDANTIC_V2:
            @field_validator("title")
            @classmethod
            def validate_title(cls, v: str) -> str:
                if not v or not v.strip():
                    raise ValueError("Title cannot be blank.")
                return v.strip()
        else:
            @field_validator("title")
            def validate_title(cls, v: str) -> str:
                if not v or not v.strip():
                    raise ValueError("Title cannot be blank.")
                return v.strip()

        def get_dict(self) -> Dict[str, Any]:
            if hasattr(self, "model_dump"):
                return self.model_dump()
            return self.dict()

else:
    # Fallback validation classes if Pydantic is not installed
    class ChatRequest:
        def __init__(self, **kwargs):
            raw_msg = kwargs.get("message", "")
            if not isinstance(raw_msg, str) or not raw_msg.strip():
                raise ValueError("Message cannot be empty or only whitespace.")
            if len(raw_msg) > 8000:
                raise ValueError("Message exceeds maximum length of 8000 characters.")
            self.message = raw_msg.strip()
            self.conversation_id = kwargs.get("conversation_id")
            self.model = kwargs.get("model")
            self.temperature = float(kwargs.get("temperature", 0.7) or 0.7)

        def model_dump(self) -> Dict[str, Any]:
            return {
                "message": self.message,
                "conversation_id": self.conversation_id,
                "model": self.model,
                "temperature": self.temperature,
            }

        def get_dict(self) -> Dict[str, Any]:
            return self.model_dump()

    class ConversationCreateRequest:
        def __init__(self, **kwargs):
            self.title = (kwargs.get("title") or "").strip() or None

        def model_dump(self) -> Dict[str, Any]:
            return {"title": self.title}

        def get_dict(self) -> Dict[str, Any]:
            return self.model_dump()

    class ConversationRenameRequest:
        def __init__(self, **kwargs):
            title = kwargs.get("title", "")
            if not isinstance(title, str) or not title.strip():
                raise ValueError("Title cannot be blank.")
            self.title = title.strip()[:120]

        def model_dump(self) -> Dict[str, Any]:
            return {"title": self.title}

        def get_dict(self) -> Dict[str, Any]:
            return self.model_dump()

