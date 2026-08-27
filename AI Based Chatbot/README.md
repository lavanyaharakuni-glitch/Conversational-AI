# ✦ ConversaAI — Production Conversational AI Engine

> An enterprise-grade, full-stack Conversational AI Chatbot powered by **Python Flask**, real-time **NLP Preprocessing**, **Google Gemini API**, and a modern **Vanilla JavaScript / CSS3** SaaS interface.

---

## 1. Project Overview

**ConversaAI** is a production-quality conversational AI application designed for software engineers, researchers, and technical learners. It combines high-performance natural language processing (NLP), multi-turn conversation memory, and Google's Gemini models with a responsive, developer-focused user interface.

Unlike generic chatbot wrappers, ConversaAI implements a strict **defense-in-depth pipeline**: incoming user prompts are normalized and classified for intent and domain topics before being dispatched to Google Gemini via the backend. The frontend communicates exclusively with the Flask REST API, ensuring API keys and server credentials remain protected.

---

## 2. Key Features

- **✦ Multi-Turn Conversational Memory**: Context-aware conversations across consecutive prompts.
- **🎤 Voice Input (Web Speech API)**: Real-time speech-to-text with animated pulse recording indicator.
- **📎 File & Code Snippet Attachments**: Seamless file reader for `.txt`, `.py`, `.js`, `.json`, `.csv`, `.md`, `.sql` with preview pill bar and automatic prompt injection.
- **🔊 Text-to-Speech (TTS)**: Instant speech synthesis allowing users to listen to AI responses aloud.
- **🧠 Modular NLP Service**:
  - **Text Normalization**: Strips unsafe control characters, excessive whitespace, and validates bounds.
  - **Intent Detection**: Classifies requests into `greeting`, `coding_question`, `technical_question`, `question`, `general_information`, `farewell`, or `unknown`.
  - **Topic Extraction**: Extracts domain topics (e.g. *Python*, *Flask*, *NLP*, *AI & Machine Learning*, *Databases*, *Cloud & DevOps*, *APIs*, *Frontend*).
- **⚡ Resilient Multi-Tier Gemini API Engine**:
  - **Tier 1**: Modern `google-genai` SDK.
  - **Tier 2**: Legacy `google-generativeai` SDK.
  - **Tier 3**: Zero-dependency direct REST HTTP API via standard library `urllib.request`.
  - **Model Fallback Cascade**: Primary model -> `gemini-2.5-flash` -> `gemini-2.0-flash` -> `gemini-1.5-flash` -> `gemini-1.5-pro`.
- **💻 Full Markdown & Syntax Highlighting**:
  - Built-in lightweight zero-dependency parser for headings, bold, italics, tables, lists, and blockquotes.
  - Syntax highlighter for Python, JavaScript, HTML, CSS, SQL, JSON, and Bash with instant "Copy Code" buttons.
- **📊 Real-time AI Context Panel**:
  - Displays detected intent, matched confidence, topic tags, and message/token statistics.
  - Interactive **7-step pipeline visualizer** that animates live as messages are processed.
- **📁 Conversation History & Management**:
  - Date-grouped history (*Today*, *Yesterday*, *Previous 7 Days*, *Older*).
  - Search filter, inline rename, and conversation deletion.
  - Dual persistence (LocalStorage client caching + Flask server session tracking).
  - Export conversations to Markdown (`.md`) and JSON (`.json`).
- **🎨 Premium SaaS Aesthetic**:
  - Dark mode (`#0B0D12`) and Light mode (`#F7F8FA`) with smooth transitions.
  - Glassmorphism panels, soft borders, and responsive desktop/tablet/mobile layouts.
- **🛡️ Enterprise Security**:
  - Gemini API key strictly isolated on the backend.
  - Request validation via cross-compatible Pydantic v1/v2 models with pure-Python fallback.
  - CORS security policies and sanitized error responses.

---

## 3. Architecture & Data Flow

```text
┌─────────────────────────────────────────────────────────────┐
│                   ConversaAI Web Client                     │
│                 (HTML5 + CSS3 + Vanilla JS)                 │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ 1. POST /api/chat (JSON)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask REST API Layer                     │
│          (Application Factory, CORS, Pydantic Schema)       │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ 2. Clean & Preprocess
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                         NLP Service                         │
│  • Text Normalization   • Intent Detection                  │
│  • Topic Extraction     • Confidence Scoring                │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ 3. Multi-turn Session Memory
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    Conversation Service                     │
│           (Session Store, Turn Assembly, Stats)             │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ 4. Prompt + Context + System Prompt
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                       Gemini Service                        │
│         (Tier 1: SDK -> Tier 2: Legacy -> Tier 3: REST)     │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               │ 5. Google AI Studio Endpoint
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      Google Gemini API                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Technology Stack

### Frontend
- **HTML5**: Semantic markup, ARIA accessibility, responsive metadata.
- **CSS3**: CSS custom properties, glassmorphism, flexbox/grid, dark/light themes.
- **Vanilla JavaScript (ES6+)**: Zero external UI framework dependencies.
- **Web Speech API**: Browser speech recognition & SpeechSynthesis utterance reader.
- **FileReader API**: Client-side document parser.
- **Fetch API**: Asynchronous REST communication with Flask.
- **Custom Markdown & Syntax Highlighter**: Client-side rendering with language detection and clipboard APIs.

### Backend
- **Python 3.11+**
- **Flask**: Application factory routing and blueprints.
- **Flask-CORS**: Cross-origin request headers and security.
- **Pydantic**: Robust schema parsing and validation.
- **python-dotenv**: Environment configuration management.
- **Gunicorn**: Production WSGI HTTP server compatibility.

### AI & NLP
- **Google GenAI Python SDK (`google-genai`)**
- **Google GenerativeAI Legacy SDK (`google-generativeai`)**
- **Direct REST HTTP Fallback (`urllib.request`)**
- **ConversaAI NLP Engine**: Rule-based & regex token analysis, topic matching, and intent classification.

---

## 5. Project Structure

```text
conversa-ai/
│
├── app/
│   ├── __init__.py                # Flask Application Factory & Blueprints
│   ├── config.py                  # Configuration environments (Dev, Prod, Test)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── chat.py                # POST /api/chat endpoint
│   │   ├── health.py              # GET /api/health endpoint
│   │   └── conversations.py       # CRUD /api/conversations endpoints
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── nlp_service.py         # Text cleaning, intent detection & topic extraction
│   │   ├── gemini_service.py      # Multi-tier Google Gemini API client
│   │   └── conversation_service.py# In-memory session store & conversation memory
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── chat_models.py         # Pydantic request & response schemas
│   │
│   └── utils/
│       ├── __init__.py
│       └── helpers.py             # Token calculation, sanitization & auto-titling
│
├── frontend/
│   ├── index.html                 # Standalone frontend markup
│   ├── css/
│   │   └── style.css              # Main design system & themes
│   └── js/
│       └── app.js                 # Vanilla JS client logic
│
├── templates/
│   └── index.html                 # Flask rendered SPA template
│
├── static/
│   ├── css/
│   │   └── style.css              # Static stylesheet for Flask
│   └── js/
│       ├── app.js                 # Static JS application for Flask
│       └── script.js              # Mirrored JS application
│
├── tests/
│   ├── __init__.py                # Test package marker
│   ├── test_nlp.py                # NLP engine unit tests
│   ├── test_conversations.py      # Conversation store unit tests
│   ├── test_gemini.py             # Gemini API client unit tests
│   ├── test_config.py             # Configuration system unit tests
│   └── test_api.py                # Flask REST API integration tests
│
├── test_runner.py                 # Automated test discovery and execution script
├── run.py                         # Production / Gunicorn entry point
├── app.py                         # Root execution runner
├── .env                           # Local environment secrets (not committed)
├── .env.example                   # Configuration template
├── .gitignore                     # Git ignore rules
├── requirements.txt               # Dependencies list
└── README.md                      # Complete documentation
```

---

## 6. Installation Guide

### Prerequisites
- Python 3.11 or higher
- Git
- Google Gemini API Key ([Get one free at Google AI Studio](https://aistudio.google.com/))

---

## 7. Virtual Environment Setup

### Windows (PowerShell / Command Prompt)
```powershell
python -m venv venv
.\venv\Scripts\activate
```

### Linux / macOS
```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 8. Dependency Installation

Install all required Python packages:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 9. Google Gemini API Setup

1. Visit [Google AI Studio](https://aistudio.google.com/).
2. Sign in with your Google account and click **Create API Key**.
3. Copy your generated key string.

---

## 10. Environment Variables

Copy `.env.example` to create your local `.env` file:

```bash
cp .env.example .env
```

Open `.env` and set your API key and configuration:

```env
# =============================================================================
# ConversaAI — Environment Variables Configuration
# =============================================================================

# Your Google Gemini API Key
GEMINI_API_KEY=AIzaSyYourActualKeyHere12345

# Default Model (gemini-2.5-flash, gemini-2.0-flash, gemini-1.5-flash, gemini-1.5-pro)
GEMINI_MODEL=gemini-2.5-flash

# Server Port
FLASK_PORT=5000

# Server Debug Mode
FLASK_DEBUG=True

# Application Secret Key
SECRET_KEY=conversa-ai-secret-key-change-in-production
```

---

## 11. Running the Flask Backend

### Development Mode
```bash
python run.py
```
*(Or alternatively: `python app.py`)*

Once started, access the Web UI in your browser at:
👉 **`http://127.0.0.1:5000`**

---

## 12. API Endpoints Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/chat` | Main conversational inference endpoint (Runs NLP + Gemini) |
| `GET` | `/api/health` | Backend status, Gemini connection, and model info |
| `GET` | `/api/conversations` | List all active conversations |
| `POST` | `/api/conversations` | Create a new conversation session |
| `GET` | `/api/conversations/<id>` | Retrieve full history and stats for a conversation |
| `PUT` | `/api/conversations/<id>` | Rename conversation title |
| `DELETE` | `/api/conversations/<id>` | Delete conversation session |
| `DELETE` | `/api/conversations/<id>/messages` | Clear messages in a conversation |

---

## 13. Example API Request & Response

### Chat API Request
```http
POST /api/chat HTTP/1.1
Host: 127.0.0.1:5000
Content-Type: application/json

{
  "message": "Explain how RAG works and give a Python snippet",
  "conversation_id": "conv_9f8a2b1c",
  "model": "gemini-2.5-flash",
  "temperature": 0.7
}
```

### Chat API Response
```json
{
  "confidence": 0.92,
  "conversation_id": "conv_9f8a2b1c",
  "intent": "technical_question",
  "model": "gemini-2.5-flash",
  "response": "### Understanding Retrieval-Augmented Generation (RAG)\n\nRAG combines retrieval systems with LLMs...\n\n```python\n# Basic RAG embedding retrieval\nimport numpy as np\n\ndef cosine_similarity(a, b):\n    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))\n```",
  "stats": {
    "ai_messages": 1,
    "estimated_tokens": 340,
    "latest_intent": "technical_question",
    "topics": ["RAG", "LLM", "Python"],
    "total_messages": 2,
    "user_messages": 1
  },
  "success": true,
  "topics": ["RAG", "LLM", "Python"]
}
```

### Health API Response
```json
{
  "api_key_configured": true,
  "app": "ConversaAI",
  "default_model": "gemini-2.5-flash",
  "gemini": "connected",
  "status": "healthy",
  "version": "1.0.0"
}
```

---

## 14. Troubleshooting & Error Handling

| Issue | Likely Cause | Resolution |
|---|---|---|
| `Gemini API key is not configured` | Missing `GEMINI_API_KEY` in `.env` | Set your key in `.env` and restart the server. |
| `API_KEY_INVALID` (400) | Incorrect API key string | Generate a new key at [Google AI Studio](https://aistudio.google.com/). |
| `RESOURCE_EXHAUSTED` (429) | Gemini API free quota reached | Wait a few minutes or switch to `gemini-1.5-flash` in Settings. |
| `Port 5000 in use` | Another process is bound to port 5000 | Set `FLASK_PORT=5001` in `.env` and restart. |
| Code block formatting issues | Malformed markdown in prompt | The parser handles standard GitHub-flavored 3-backtick fenced blocks. |

---

## 15. Security Best Practices

1. **Zero Secret Leakage**: The Gemini API key is never transmitted to the browser or stored in frontend JavaScript files.
2. **Input Sanitization**: Raw prompts are stripped of dangerous control characters, preventing terminal injections and null-byte exploits.
3. **Pydantic Validation**: All API bodies are strictly validated against typing rules and length limits (up to 8,000 characters).
4. **Environment Isolation**: `.gitignore` is configured to prevent accidental commits of `.env` files or secret tokens.

---

## 16. Future Improvements & Scaling

- **Persistent Vector Database**: Integrate ChromaDB or Pinecone for permanent document RAG.
- **Transformer NLP Classifier**: Plug in HuggingFace `sentence-transformers` for multi-label zero-shot classification.
- **SQL / Redis Memory Backend**: Swap the in-memory `ConversationService` for PostgreSQL or Redis sessions.
- **Streaming Responses**: Enable Server-Sent Events (SSE) with `response.stream` for real-time word-by-word streaming.

---

## 17. Production Deployment Instructions

### Deploying with Gunicorn & Nginx

1. **Install Gunicorn**:
   ```bash
   pip install gunicorn
   ```

2. **Run with Gunicorn (4 worker threads)**:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 "run:app"
   ```

3. **Sample Systemd Service (`/etc/systemd/system/conversa.service`)**:
   ```ini
   [Unit]
   Description=ConversaAI Flask Application
   After=network.target

   [Service]
   User=www-data
   WorkingDirectory=/var/www/conversa-ai
   Environment="PATH=/var/www/conversa-ai/venv/bin"
   ExecStart=/var/www/conversa-ai/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 "run:app"
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```

4. **Nginx Reverse Proxy Config**:
   ```nginx
   server {
       listen 80;
       server_name conversa.yourdomain.com;

       location / {
           proxy_pass http://127.0.0.1:5000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   ```

---

## License
MIT License. Built for production demonstrations, AI/NLP engineering portfolios, and enterprise AI workshops.
