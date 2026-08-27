"""
ConversaAI - Application Entrypoint
==================================
Run directly with Python:
    python run.py

Or with Gunicorn in production:
    gunicorn -w 4 -b 0.0.0.0:5000 run:app
"""

import os
from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = os.getenv("FLASK_DEBUG", "True").lower() in ("true", "1", "yes")

    print("\n" + "=" * 62)
    print(" ✦ ConversaAI — Production Conversational AI Engine ✦")
    print("=" * 62)
    print(f" 🚀 Server running at: http://127.0.0.1:{port}")
    print(f" 🔧 Mode: {'Development (Debug ON)' if debug else 'Production'}")
    print(" 🧠 Architecture: UI -> Flask REST -> NLP -> Gemini API")
    print("=" * 62 + "\n")

    app.run(host="0.0.0.0", port=port, debug=debug)
