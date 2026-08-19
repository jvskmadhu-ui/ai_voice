"""Application, authentication, and assistant HTTP routes."""
import hmac
import secrets
from functools import wraps
from urllib.parse import urlencode
from flask import Blueprint, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from .brain import AssistantBrain
from .database import get_db
from .wikipedia import lookup

assistant = Blueprint("assistant", __name__)

@assistant.before_request
def protect_post_requests():
    """Reject cross-site form and API submissions."""
    if request.method != "POST":
        return None
    supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    if expected and hmac.compare_digest(supplied, expected):
        return None
    if request.path.startswith("/api/"):
        return jsonify(error="Your session expired. Refresh the page and try again."), 400
    return "Invalid or expired form. Refresh the page and try again.", 400

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session: return jsonify(error="Please sign in to use Ava."), 401
        return view(*args, **kwargs)
    return wrapped

@assistant.get("/")
def index():
    if "user_id" not in session: return redirect(url_for("assistant.login"))
    return render_template("index.html", user_name=session.get("user_name", "Friend"))

@assistant.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email, password = request.form.get("email", "").strip().lower(), request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear(); session.update(user_id=user["id"], user_name=user["name"], csrf_token=secrets.token_urlsafe(24))
            return redirect(url_for("assistant.index"))
        error = "Incorrect email or password."
    return render_template("auth.html", mode="login", error=error)

@assistant.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        name, email, password = request.form.get("name", "").strip(), request.form.get("email", "").strip().lower(), request.form.get("password", "")
        if len(name) < 2: error = "Please enter your name."
        elif "@" not in email: error = "Please enter a valid email address."
        elif len(password) < 8: error = "Password must be at least 8 characters."
        else:
            db = get_db()
            try:
                cursor = db.execute("INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)", (name, email, generate_password_hash(password))); db.commit()
            except Exception: error = "An account with that email already exists."
            else:
                session.clear(); session.update(user_id=cursor.lastrowid, user_name=name, csrf_token=secrets.token_urlsafe(24))
                return redirect(url_for("assistant.index"))
    return render_template("auth.html", mode="register", error=error)

@assistant.post("/logout")
def logout(): session.clear(); return redirect(url_for("assistant.login"))

@assistant.get("/health")
def health(): return jsonify(status="ok", service="ai-voice-assistant")

@assistant.get("/api/messages")
@login_required
def messages():
    rows = get_db().execute("SELECT role, text, source_url, source_title FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT 24", (session["user_id"],)).fetchall()
    return jsonify(messages=[dict(row) for row in reversed(rows)])

@assistant.post("/api/search")
@login_required
def web_search():
    payload = request.get_json(silent=True) or {}
    query = payload.get("query", "")
    if not isinstance(query, str) or not query.strip(): return jsonify(error="Please enter something to search for."), 400
    clean_query = query.strip()[:300]
    search_url = "https://www.google.com/search?" + urlencode({"q": clean_query})
    db = get_db()
    db.execute("INSERT INTO searches (user_id, query, search_url) VALUES (?, ?, ?)", (session["user_id"], clean_query, search_url))
    db.commit()
    return jsonify(url=search_url)

@assistant.get("/api/searches")
@login_required
def search_history():
    rows = get_db().execute("SELECT query, search_url, created_at FROM searches WHERE user_id = ? ORDER BY id DESC LIMIT 20", (session["user_id"],)).fetchall()
    return jsonify(searches=[dict(row) for row in rows])

@assistant.post("/api/chat")
@login_required
def chat():
    payload, db = request.get_json(silent=True) or {}, get_db(); message = payload.get("message", "")
    if not isinstance(message, str) or not message.strip(): return jsonify(error="Please provide a message."), 400
    previous = db.execute("SELECT role, text FROM messages WHERE user_id = ? ORDER BY id DESC LIMIT 12", (session["user_id"],)).fetchall()
    fact = lookup(message) if _is_question(message) else None
    response = fact["summary"] if fact else AssistantBrain().reply(message, [dict(row) for row in previous])
    source_url, source_title = (fact["url"], "Wikipedia: " + fact["title"]) if fact else (None, None)
    db.executemany("INSERT INTO messages (user_id, role, text, source_url, source_title) VALUES (?, ?, ?, ?, ?)", ((session["user_id"], "user", message.strip(), None, None), (session["user_id"], "assistant", response, source_url, source_title))); db.commit()
    return jsonify(reply=response, source_url=source_url, source_title=source_title)

def _is_question(message: str) -> bool:
    normalized = message.strip().lower()
    starters = ("who ", "what ", "where ", "when ", "why ", "how ", "which ", "tell me about", "explain ")
    return normalized.endswith("?") or normalized.startswith(starters)

@assistant.post("/api/reset")
@login_required
def reset():
    db = get_db(); db.execute("DELETE FROM messages WHERE user_id = ?", (session["user_id"],)); db.commit()
    return jsonify(status="reset")
