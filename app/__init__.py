"""Ava AI voice assistant application factory."""
import os
import secrets
from pathlib import Path
from flask import Flask


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(SECRET_KEY=os.environ.get("SECRET_KEY", secrets.token_urlsafe(32)), DATABASE=str(Path(app.instance_path) / "ava.sqlite3"), MAX_HISTORY_MESSAGES=12, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE", "false").lower() == "true", MAX_CONTENT_LENGTH=16 * 1024)
    if test_config: app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    from .database import init_app
    from .routes import assistant
    init_app(app)
    app.register_blueprint(assistant)

    @app.context_processor
    def security_context():
        from flask import session
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_urlsafe(24)
        return {"csrf_token": session["csrf_token"]}

    @app.errorhandler(404)
    def not_found(_error):
        return app.send_static_file("404.html"), 404

    @app.errorhandler(500)
    def server_error(_error):
        return app.send_static_file("500.html"), 500
    return app
