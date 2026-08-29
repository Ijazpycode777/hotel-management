import bcrypt
from flask import Blueprint, request, session, redirect, url_for, jsonify
from models import db, User
from utils.validation import (
    validate_username,
    validate_password,
    validate_hotel_name,
)

auth_bp = Blueprint("auth", __name__)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    hotel_name = (data.get("hotel_name") or "").strip()

    # Validate
    valid, msg = validate_username(username)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    valid, msg = validate_password(password)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    valid, msg = validate_hotel_name(hotel_name)
    if not valid:
        return jsonify({"success": False, "error": msg}), 400

    # Check uniqueness
    if User.query.filter_by(username=username).first():
        return jsonify({"success": False, "error": "Username already exists."}), 409

    # Create user
    user = User(
        username=username,
        password_hash=hash_password(password),
        hotel_name=hotel_name,
    )
    db.session.add(user)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return (
            jsonify({"success": False, "error": "Registration failed. Please try again."}),
            500,
        )

    return jsonify({"success": True, "message": "Registration successful. Please log in."})


@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"success": False, "error": "Username and password are required."}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password(password, user.password_hash):
        return jsonify({"success": False, "error": "Invalid username or password."}), 401

    session["user_id"] = user.id
    session["username"] = user.username
    session.permanent = True

    return jsonify({"success": True, "message": "Login successful."})


@auth_bp.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out successfully."})
