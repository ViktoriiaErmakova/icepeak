from flask import Blueprint, request, jsonify
from models import User
from extensions import db

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Авторизация пользователя
    ---
    parameters:
      - name: name
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Успешный логин
    """
    name = request.form.get("name")
    if not name:
        return jsonify({"error": "Name required"}), 400
    user = User.query.filter_by(name=name).first()
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": f"Welcome {user.name}"})
