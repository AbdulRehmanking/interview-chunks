"""
CHUNK 01 — JWT Authentication + API Key + Role-Based Access
=============================================================
Covers:
- User Register / Login
- JWT Access + Refresh Tokens
- Role-Based Access Control (admin / user)
- API Key Authentication
- Rate Limiting
- Input Validation
"""

from flask import Flask, jsonify, request
from flask_jwt_extended import (
    JWTManager, create_access_token,
    create_refresh_token, jwt_required,
    get_jwt_identity
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv
from datetime import timedelta
from functools import wraps
import os

load_dotenv()

app = Flask(__name__)

# ── Security Config ──────────────────────────────────────────
app.config["JWT_SECRET_KEY"]            = os.getenv("JWT_SECRET_KEY", "fallback-secret")
app.config["JWT_ACCESS_TOKEN_EXPIRES"]  = timedelta(hours=1)
app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=30)

jwt     = JWTManager(app)
limiter = Limiter(app=app, key_func=get_remote_address,
                  default_limits=["200 per day", "50 per hour"])

# ── Fake DB ───────────────────────────────────────────────────
users_db = {
    "admin@test.com": {"password": "admin123", "role": "admin"},
    "user@test.com":  {"password": "user123",  "role": "user"},
}

# ── Decorators ────────────────────────────────────────────────
def role_required(role):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            email = get_jwt_identity()
            user  = users_db.get(email)
            if not user or user["role"] != role:
                return jsonify({"error": "Access denied"}), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def require_api_key(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        key = request.headers.get("X-API-KEY")
        if key != os.getenv("API_KEY", "secret-api-key"):
            return jsonify({"error": "Invalid API Key"}), 403
        return fn(*args, **kwargs)
    return wrapper

# ── Routes ────────────────────────────────────────────────────
@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email and password required"}), 400
    if data["email"] in users_db:
        return jsonify({"error": "User already exists"}), 409
    users_db[data["email"]] = {"password": data["password"], "role": "user"}
    return jsonify({"message": "Registered successfully"}), 201


@app.route("/login", methods=["POST"])
@limiter.limit("5 per minute")
def login():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    user = users_db.get(data.get("email"))
    if not user or user["password"] != data.get("password"):
        return jsonify({"error": "Invalid credentials"}), 401
    return jsonify({
        "access_token":  create_access_token(identity=data["email"]),
        "refresh_token": create_refresh_token(identity=data["email"]),
    }), 200


@app.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    return jsonify({"message": f"Welcome {get_jwt_identity()}"}), 200


@app.route("/admin", methods=["GET"])
@role_required("admin")
def admin_panel():
    return jsonify({"message": "Admin access granted",
                    "users": list(users_db.keys())}), 200


@app.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    return jsonify({
        "access_token": create_access_token(identity=get_jwt_identity())
    }), 200


@app.route("/api/data", methods=["GET"])
@require_api_key
def api_data():
    return jsonify({"message": "API Key verified", "data": [1, 2, 3]}), 200


if __name__ == "__main__":
    app.run(debug=True)
