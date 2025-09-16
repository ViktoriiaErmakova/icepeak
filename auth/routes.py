from flask import Blueprint, request, jsonify
from models import User, UserStatus
from extensions import db

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Авторизация пользователя
    ---
    parameters:
      - name: login
        in: formData
        type: string
        required: true
      - name: password
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Успешный логин
      401:
        description: Неверные учетные данные
    """
    data = request.get_json() or request.form
    login = data.get("login")
    password = data.get("password")
    
    if not login or not password:
        return jsonify({"error": "Login and password required"}), 400
    
    user = User.query.filter_by(login=login).first()
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    # In production, use proper password hashing
    if user.password != password:
        return jsonify({"error": "Invalid password"}), 401
    
    return jsonify({
        "message": f"Welcome {user.name or user.login}",
        "user": {
            "id": user.id,
            "login": user.login,
            "name": user.name,
            "status": user.status
        }
    })

@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Регистрация пользователя
    ---
    parameters:
      - name: login
        in: formData
        type: string
        required: true
      - name: password
        in: formData
        type: string
        required: true
      - name: name
        in: formData
        type: string
        required: false
    responses:
      201:
        description: Пользователь зарегистрирован
      400:
        description: Ошибка валидации
    """
    data = request.get_json() or request.form
    login = data.get("login")
    password = data.get("password")
    name = data.get("name")
    
    if not login or not password:
        return jsonify({"error": "Login and password required"}), 400
    
    # Check if user already exists
    if User.query.filter_by(login=login).first():
        return jsonify({"error": "User with this login already exists"}), 400
    
    try:
        user = User(
            login=login,
            password=password,  # In production, hash this password
            name=name
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            "message": "User registered successfully",
            "user": {
                "id": user.id,
                "login": user.login,
                "name": user.name
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
