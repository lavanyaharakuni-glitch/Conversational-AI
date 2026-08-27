"""
ConversaAI - Application Factory
================================
Initializes Flask app, registers API blueprints, enables CORS,
and configures web UI routes and global error handlers.
"""

import os
import logging
from flask import Flask, render_template, send_from_directory, jsonify, request
from app.config import get_config


def create_app(config_class=None, test_config=None) -> Flask:
    """
    Creates and configures an instance of the ConversaAI Flask application.
    """
    # Base paths
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    template_dir = os.path.join(base_dir, "templates")
    static_dir = os.path.join(base_dir, "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
        static_url_path="/static"
    )

    # Load configuration
    if config_class is None:
        config_class = get_config()
    app.config.from_object(config_class)

    if test_config:
        app.config.update(test_config)

    # Configure Logging
    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO").upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s"
    )

    # Initialize CORS
    try:
        from flask_cors import CORS
        CORS(app, resources={r"/api/*": {"origins": "*"}})
    except ImportError:
        logging.warning("Flask-CORS not installed; proceeding without CORS middleware.")

    # Register Blueprints
    from app.routes.chat import chat_bp
    from app.routes.health import health_bp
    from app.routes.conversations import conversations_bp

    app.register_blueprint(chat_bp)
    app.register_blueprint(health_bp)
    app.register_blueprint(conversations_bp)

    # Web UI Routes
    @app.route("/", methods=["GET"])
    def index():
        """Renders the main ConversaAI Single Page Application."""
        index_path = os.path.join(template_dir, "index.html")
        if os.path.exists(index_path):
            return render_template("index.html")
        
        frontend_index = os.path.join(base_dir, "frontend", "index.html")
        if os.path.exists(frontend_index):
            return send_from_directory(os.path.join(base_dir, "frontend"), "index.html")
        
        return "ConversaAI web UI file not found.", 404

    # Standalone /frontend route compatibility
    @app.route("/frontend/<path:filename>")
    def serve_frontend_assets(filename):
        return send_from_directory(os.path.join(base_dir, "frontend"), filename)

    # Global Error Handlers
    @app.errorhandler(400)
    def bad_request_error(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Bad request", "details": str(error)}), 400
        return "400 - Bad Request", 400

    @app.errorhandler(404)
    def not_found_error(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Endpoint not found", "path": request.path}), 404
        return "404 - Resource Not Found", 404

    @app.errorhandler(405)
    def method_not_allowed_error(error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Method not allowed for this endpoint", "method": request.method}), 405
        return "405 - Method Not Allowed", 405

    @app.errorhandler(500)
    def internal_server_error(error):
        logging.error(f"Internal server error: {error}", exc_info=True)
        if request.path.startswith("/api/"):
            return jsonify({
                "error": "Internal server error. Please check server logs.",
                "status": 500
            }), 500
        return "500 - Internal Server Error", 500

    return app

