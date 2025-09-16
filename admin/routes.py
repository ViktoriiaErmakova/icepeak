from flask import Blueprint, request, jsonify
from models import EventType, UserStatus, Role
from extensions import db

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")

# EventType CRUD
@admin_bp.route("/event-types", methods=["GET"])
def get_event_types():
    """
    Get all event types
    ---
    responses:
      200:
        description: List of event types
    """
    event_types = EventType.query.all()
    return jsonify({
        'event_types': [{
            'id': et.id,
            'name': et.name
        } for et in event_types]
    })

@admin_bp.route("/event-types/<int:type_id>", methods=["GET"])
def get_event_type(type_id):
    """
    Get event type by ID
    ---
    parameters:
      - name: type_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Event type details
      404:
        description: Event type not found
    """
    event_type = EventType.query.get_or_404(type_id)
    return jsonify({
        'id': event_type.id,
        'name': event_type.name
    })

@admin_bp.route("/event-types", methods=["POST"])
def create_event_type():
    """
    Create new event type
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
    responses:
      201:
        description: Event type created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    if EventType.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Event type with this name already exists'}), 400
    
    try:
        event_type = EventType(name=data['name'])
        db.session.add(event_type)
        db.session.commit()
        return jsonify({
            'message': 'Event type created successfully',
            'event_type': {
                'id': event_type.id,
                'name': event_type.name
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route("/event-types/<int:type_id>", methods=["PUT"])
def update_event_type(type_id):
    """
    Update event type
    ---
    parameters:
      - name: type_id
        in: path
        type: integer
        required: true
      - name: name
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Event type updated successfully
      404:
        description: Event type not found
    """
    event_type = EventType.query.get_or_404(type_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if new name is already taken by another event type
    existing = EventType.query.filter_by(name=data['name']).first()
    if existing and existing.id != type_id:
        return jsonify({'error': 'Event type with this name already exists'}), 400
    
    try:
        event_type.name = data['name']
        db.session.commit()
        
        return jsonify({
            'message': 'Event type updated successfully',
            'event_type': {
                'id': event_type.id,
                'name': event_type.name
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route("/event-types/<int:type_id>", methods=["DELETE"])
def delete_event_type(type_id):
    """
    Delete event type
    ---
    parameters:
      - name: type_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Event type deleted successfully
      404:
        description: Event type not found
      400:
        description: Cannot delete event type in use
    """
    event_type = EventType.query.get_or_404(type_id)
    
    # Check if event type is in use
    from models import Event
    if Event.query.filter_by(type_id=type_id).first():
        return jsonify({'error': 'Cannot delete event type that is in use'}), 400
    
    try:
        db.session.delete(event_type)
        db.session.commit()
        
        return jsonify({'message': 'Event type deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# UserStatus CRUD
@admin_bp.route("/user-statuses", methods=["GET"])
def get_user_statuses():
    """
    Get all user statuses
    ---
    responses:
      200:
        description: List of user statuses
    """
    user_statuses = UserStatus.query.all()
    return jsonify({
        'user_statuses': [{
            'id': us.id,
            'name': us.name
        } for us in user_statuses]
    })

@admin_bp.route("/user-statuses/<int:status_id>", methods=["GET"])
def get_user_status(status_id):
    """
    Get user status by ID
    ---
    parameters:
      - name: status_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User status details
      404:
        description: User status not found
    """
    user_status = UserStatus.query.get_or_404(status_id)
    return jsonify({
        'id': user_status.id,
        'name': user_status.name
    })

@admin_bp.route("/user-statuses", methods=["POST"])
def create_user_status():
    """
    Create new user status
    ---
    parameters:
      - name: name
        in: formData
        type: string
        required: true
    responses:
      201:
        description: User status created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if user status already exists
    if UserStatus.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'User status with this name already exists'}), 400
    
    try:
        user_status = UserStatus(name=data['name'])
        db.session.add(user_status)
        db.session.commit()
        
        return jsonify({
            'message': 'User status created successfully',
            'user_status': {
                'id': user_status.id,
                'name': user_status.name
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route("/user-statuses/<int:status_id>", methods=["PUT"])
def update_user_status(status_id):
    """
    Update user status
    ---
    parameters:
      - name: status_id
        in: path
        type: integer
        required: true
      - name: name
        in: formData
        type: string
        required: true
    responses:
      200:
        description: User status updated successfully
      404:
        description: User status not found
    """
    user_status = UserStatus.query.get_or_404(status_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if new name is already taken by another user status
    existing = UserStatus.query.filter_by(name=data['name']).first()
    if existing and existing.id != status_id:
        return jsonify({'error': 'User status with this name already exists'}), 400
    
    try:
        user_status.name = data['name']
        db.session.commit()
        
        return jsonify({
            'message': 'User status updated successfully',
            'user_status': {
                'id': user_status.id,
                'name': user_status.name
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route("/user-statuses/<int:status_id>", methods=["DELETE"])
def delete_user_status(status_id):
    """
    Delete user status
    ---
    parameters:
      - name: status_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User status deleted successfully
      404:
        description: User status not found
      400:
        description: Cannot delete user status in use
    """
    user_status = UserStatus.query.get_or_404(status_id)
    
    # Check if user status is in use
    from models import User
    if User.query.filter_by(status=status_id).first():
        return jsonify({'error': 'Cannot delete user status that is in use'}), 400
    
    try:
        db.session.delete(user_status)
        db.session.commit()
        
        return jsonify({'message': 'User status deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Role CRUD
@admin_bp.route("/roles", methods=["GET"])
def get_roles():
    """
    Get all roles
    ---
    responses:
      200:
        description: List of roles
    """
    roles = Role.query.all()
    return jsonify({
        'roles': [{
            'id': role.id,
            'name': role.name
        } for role in roles]
    })

@admin_bp.route("/roles/<int:role_id>", methods=["GET"])
def get_role(role_id):
    """
    Get role by ID
    ---
    parameters:
      - name: role_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Role details
      404:
        description: Role not found
    """
    role = Role.query.get_or_404(role_id)
    return jsonify({
        'id': role.id,
        'name': role.name
    })

@admin_bp.route("/roles", methods=["POST"])
def create_role():
    """
    Create new role
    ---
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            name:
              type: string
    responses:
      201:
        description: Role created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if role already exists
    if Role.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Role with this name already exists'}), 400
    
    try:
        role = Role(name=data['name'])
        db.session.add(role)
        db.session.commit()
        
        return jsonify({
            'message': 'Role created successfully',
            'role': {
                'id': role.id,
                'name': role.name
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
    

@admin_bp.route("/roles/<int:role_id>", methods=["PUT"])
def update_role(role_id):
    """
    Update role
    ---
    parameters:
      - name: role_id
        in: path
        type: integer
        required: true
      - name: name
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Role updated successfully
      404:
        description: Role not found
    """
    role = Role.query.get_or_404(role_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if new name is already taken by another role
    existing = Role.query.filter_by(name=data['name']).first()
    if existing and existing.id != role_id:
        return jsonify({'error': 'Role with this name already exists'}), 400
    
    try:
        role.name = data['name']
        db.session.commit()
        
        return jsonify({
            'message': 'Role updated successfully',
            'role': {
                'id': role.id,
                'name': role.name
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route("/roles/<int:role_id>", methods=["DELETE"])
def delete_role(role_id):
    """
    Delete role
    ---
    parameters:
      - name: role_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Role deleted successfully
      404:
        description: Role not found
      400:
        description: Cannot delete role in use
    """
    role = Role.query.get_or_404(role_id)
    
    # Check if role is in use
    from models import UserRole
    if UserRole.query.filter_by(role_id=role_id, active=True).first():
        return jsonify({'error': 'Cannot delete role that is assigned to users'}), 400
    
    try:
        db.session.delete(role)
        db.session.commit()
        
        return jsonify({'message': 'Role deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
