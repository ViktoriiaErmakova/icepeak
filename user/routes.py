from flask import Blueprint, request, jsonify
from models import User, UserStatus, UserRole, Role
from extensions import db
from datetime import datetime

user_bp = Blueprint("user", __name__, url_prefix="/api/users")

@user_bp.route("/", methods=["GET"])
def get_users():
    """
    Get all users
    ---
    parameters:
      - name: page
        in: query
        type: integer
        required: false
        default: 1
      - name: per_page
        in: query
        type: integer
        required: false
        default: 10
    responses:
      200:
        description: List of users
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    users = User.query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'users': [{
            'id': user.id,
            'login': user.login,
            'name': user.name,
            'status': user.status,
            'dialog_id': user.dialog_id,
                   'linkedin_url': user.linkedin_url,
                   'interests': user.interests,
                   'topic_descriptions': user.topic_descriptions,
                   'social_media_description': user.social_media_description,
                   'participant_data': user.participant_data
        } for user in users.items],
        'total': users.total,
        'pages': users.pages,
        'current_page': page
    })

@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """
    Get user by ID
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User details
      404:
        description: User not found
    """
    user = User.query.get_or_404(user_id)
    return jsonify({
        'id': user.id,
        'login': user.login,
        'name': user.name,
        'status': user.status,
        'dialog_id': user.dialog_id,
                   'linkedin_url': user.linkedin_url,
                   'interests': user.interests,
                   'topic_descriptions': user.topic_descriptions,
                   'social_media_description': user.social_media_description,
                   'participant_data': user.participant_data
    })

@user_bp.route("/", methods=["POST"])
def create_user():
    """
    Create new user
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
      - name: status
        in: formData
        type: integer
        required: false
      - name: dialog_id
        in: formData
        type: string
        required: false
    responses:
      201:
        description: User created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    # Validate required fields
    if not data.get('login') or not data.get('password'):
        return jsonify({'error': 'Login and password are required'}), 400
    
    # Check if user already exists
    if User.query.filter_by(login=data['login']).first():
        return jsonify({'error': 'User with this login already exists'}), 400
    
    try:
        user = User(
            login=data['login'],
            password=data['password'],  # In production, hash this password
            name=data.get('name'),
            status=data.get('status'),
            dialog_id=data.get('dialog_id'),
            linkedin_url=data.get('linkedin_url'),
            interests=data.get('interests'),
            topic_descriptions=data.get('topic_descriptions'),
            social_media_description=data.get('social_media_description'),
            participant_data=data.get('participant_data')
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User created successfully',
            'user': {
                'id': user.id,
                'login': user.login,
                'name': user.name,
                'status': user.status,
                'dialog_id': user.dialog_id,
                   'linkedin_url': user.linkedin_url,
                   'interests': user.interests,
                   'topic_descriptions': user.topic_descriptions,
                   'social_media_description': user.social_media_description,
                   'participant_data': user.participant_data
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route("/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    """
    Update user
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
      - name: login
        in: formData
        type: string
        required: false
      - name: password
        in: formData
        type: string
        required: false
      - name: name
        in: formData
        type: string
        required: false
      - name: status
        in: formData
        type: integer
        required: false
      - name: dialog_id
        in: formData
        type: string
        required: false
    responses:
      200:
        description: User updated successfully
      404:
        description: User not found
    """
    user = User.query.get_or_404(user_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    try:
        if 'login' in data:
            # Check if new login is already taken by another user
            existing_user = User.query.filter_by(login=data['login']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'error': 'Login already taken by another user'}), 400
            user.login = data['login']
        
        if 'password' in data:
            user.password = data['password']  # In production, hash this password
        
        if 'name' in data:
            user.name = data['name']
        
        if 'status' in data:
            user.status = data['status']
        
        if 'dialog_id' in data:
            user.dialog_id = data['dialog_id']
        
        if 'linkedin_url' in data:
            user.linkedin_url = data['linkedin_url']
        
        if 'interests' in data:
            user.interests = data['interests']
        
        if 'topic_descriptions' in data:
            user.topic_descriptions = data['topic_descriptions']
        
        if 'social_media_description' in data:
            user.social_media_description = data['social_media_description']
        
        if 'participant_data' in data:
            user.participant_data = data['participant_data']
        
        db.session.commit()
        
        return jsonify({
            'message': 'User updated successfully',
            'user': {
                'id': user.id,
                'login': user.login,
                'name': user.name,
                'status': user.status,
                'dialog_id': user.dialog_id,
                   'linkedin_url': user.linkedin_url,
                   'interests': user.interests,
                   'topic_descriptions': user.topic_descriptions,
                   'social_media_description': user.social_media_description,
                   'participant_data': user.participant_data
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    """
    Delete user
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User deleted successfully
      404:
        description: User not found
    """
    user = User.query.get_or_404(user_id)
    
    try:
        db.session.delete(user)
        db.session.commit()
        
        return jsonify({'message': 'User deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route("/<int:user_id>/roles", methods=["GET"])
def get_user_roles(user_id):
    """
    Get user roles
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User roles
      404:
        description: User not found
    """
    user = User.query.get_or_404(user_id)
    roles = db.session.query(Role).join(UserRole).filter(
        UserRole.user_id == user_id,
        UserRole.active == True
    ).all()
    
    return jsonify({
        'user_id': user_id,
        'roles': [{'id': role.id, 'name': role.name} for role in roles]
    })

@user_bp.route("/<int:user_id>/roles", methods=["POST"])
def assign_role(user_id):
    """
    Assign role to user
    ---
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
      - name: role_id
        in: formData
        type: integer
        required: true
    responses:
      201:
        description: Role assigned successfully
      400:
        description: Invalid input data
    """
    user = User.query.get_or_404(user_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data.get('role_id'):
        return jsonify({'error': 'Role ID is required'}), 400
    
    role = Role.query.get(data['role_id'])
    if not role:
        return jsonify({'error': 'Role not found'}), 404
    
    # Check if role is already assigned
    existing_role = UserRole.query.filter_by(
        user_id=user_id, 
        role_id=data['role_id']
    ).first()
    
    if existing_role:
        if existing_role.active:
            return jsonify({'error': 'Role already assigned to user'}), 400
        else:
            existing_role.active = True
    else:
        user_role = UserRole(user_id=user_id, role_id=data['role_id'])
        db.session.add(user_role)
    
    try:
        db.session.commit()
        return jsonify({'message': 'Role assigned successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
