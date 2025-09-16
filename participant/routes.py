from flask import Blueprint, request, jsonify
from models import Participant, User, Event, ParticipantStatus, ParticipantMatch, ParticipantData
from extensions import db
from datetime import datetime

participant_bp = Blueprint("participant", __name__, url_prefix="/api/participants")

@participant_bp.route("/", methods=["GET"])
def get_participants():
    """
    Get all participants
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
      - name: event_id
        in: query
        type: integer
        required: false
      - name: user_id
        in: query
        type: integer
        required: false
      - name: status_id
        in: query
        type: integer
        required: false
    responses:
      200:
        description: List of participants
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    event_id = request.args.get('event_id', type=int)
    user_id = request.args.get('user_id', type=int)
    status_id = request.args.get('status_id', type=int)
    
    query = Participant.query
    
    if event_id:
        query = query.filter(Participant.event_id == event_id)
    if user_id:
        query = query.filter(Participant.user_id == user_id)
    if status_id:
        query = query.filter(Participant.status_id == status_id)
    
    participants = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'participants': [{
            'id': participant.id,
            'user_id': participant.user_id,
            'user_name': participant.user.name if participant.user else None,
            'event_id': participant.event_id,
            'event_name': participant.event.name if participant.event else None,
            'status_id': participant.status_id,
            'status_name': participant.status.name if participant.status else None
        } for participant in participants.items],
        'total': participants.total,
        'pages': participants.pages,
        'current_page': page
    })

@participant_bp.route("/<int:participant_id>", methods=["GET"])
def get_participant(participant_id):
    """
    Get participant by ID
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Participant details
      404:
        description: Participant not found
    """
    participant = Participant.query.get_or_404(participant_id)
    
    # Get participant data
    participant_data = ParticipantData.query.filter_by(participant_id=participant_id).first()
    
    # Get matches
    matches = db.session.query(ParticipantMatch).filter(
        (ParticipantMatch.id_p1 == participant_id) | 
        (ParticipantMatch.id_p2 == participant_id)
    ).all()
    
    return jsonify({
        'id': participant.id,
        'user_id': participant.user_id,
        'user_name': participant.user.name if participant.user else None,
        'user_login': participant.user.login if participant.user else None,
        'event_id': participant.event_id,
        'event_name': participant.event.name if participant.event else None,
        'event_time': participant.event.event_time.isoformat() if participant.event and participant.event.event_time else None,
        'status_id': participant.status_id,
        'status_name': participant.status.name if participant.status else None,
        'participant_data': {
            'id': participant_data.id,
            'chat_data_json': participant_data.chat_data_json
        } if participant_data else None,
        'matches': [{
            'id': match.id,
            'participant1_id': match.id_p1,
            'participant2_id': match.id_p2,
            'topic_to_talk': match.topic_to_talk
        } for match in matches]
    })

@participant_bp.route("/", methods=["POST"])
def create_participant():
    """
    Create new participant
    ---
    parameters:
      - name: user_id
        in: formData
        type: integer
        required: true
      - name: event_id
        in: formData
        type: integer
        required: true
      - name: status_id
        in: formData
        type: integer
        required: false
    responses:
      201:
        description: Participant created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data.get('user_id') or not data.get('event_id'):
        return jsonify({'error': 'User ID and Event ID are required'}), 400
    
    try:
        user_id = int(data['user_id'])
        event_id = int(data['event_id'])
    except (ValueError, TypeError):
        return jsonify({'error': 'User ID and Event ID must be valid integers'}), 400
    
    # Validate user exists
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # Validate event exists
    event = Event.query.get(event_id)
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    
    # Check if user is already participating in this event
    existing = Participant.query.filter_by(
        user_id=user_id,
        event_id=event_id
    ).first()
    
    if existing:
        return jsonify({'error': 'User is already participating in this event'}), 400
    
    try:
        participant = Participant(
            user_id=user_id,
            event_id=event_id,
            status_id=int(data.get('status_id')) if data.get('status_id') else None
        )
        
        db.session.add(participant)
        db.session.commit()
        
        return jsonify({
            'message': 'Participant created successfully',
            'participant': {
                'id': participant.id,
                'user_id': participant.user_id,
                'event_id': participant.event_id,
                'status_id': participant.status_id
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@participant_bp.route("/<int:participant_id>", methods=["PUT"])
def update_participant(participant_id):
    """
    Update participant
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
      - name: status_id
        in: formData
        type: integer
        required: false
    responses:
      200:
        description: Participant updated successfully
      404:
        description: Participant not found
    """
    participant = Participant.query.get_or_404(participant_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    try:
        if 'status_id' in data:
            participant.status_id = data['status_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Participant updated successfully',
            'participant': {
                'id': participant.id,
                'user_id': participant.user_id,
                'event_id': participant.event_id,
                'status_id': participant.status_id
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@participant_bp.route("/<int:participant_id>", methods=["DELETE"])
def delete_participant(participant_id):
    """
    Delete participant
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Participant deleted successfully
      404:
        description: Participant not found
    """
    participant = Participant.query.get_or_404(participant_id)
    
    try:
        # Delete related records first
        ParticipantData.query.filter_by(participant_id=participant_id).delete()
        ParticipantMatch.query.filter(
            (ParticipantMatch.id_p1 == participant_id) | 
            (ParticipantMatch.id_p2 == participant_id)
        ).delete()
        
        db.session.delete(participant)
        db.session.commit()
        
        return jsonify({'message': 'Participant deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@participant_bp.route("/<int:participant_id>/data", methods=["POST"])
def update_participant_data(participant_id):
    """
    Update participant data
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
      - name: chat_data_json
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Participant data updated successfully
      404:
        description: Participant not found
    """
    participant = Participant.query.get_or_404(participant_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data.get('chat_data_json'):
        return jsonify({'error': 'Chat data is required'}), 400
    
    try:
        participant_data = ParticipantData.query.filter_by(participant_id=participant_id).first()
        
        if participant_data:
            participant_data.chat_data_json = data['chat_data_json']
        else:
            participant_data = ParticipantData(
                participant_id=participant_id,
                chat_data_json=data['chat_data_json']
            )
            db.session.add(participant_data)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Participant data updated successfully',
            'data': {
                'id': participant_data.id,
                'participant_id': participant_data.participant_id,
                'chat_data_json': participant_data.chat_data_json
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@participant_bp.route("/<int:participant_id>/matches", methods=["POST"])
def create_participant_match(participant_id):
    """
    Create participant match
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
      - name: participant2_id
        in: formData
        type: integer
        required: true
      - name: topic_to_talk
        in: formData
        type: string
        required: false
    responses:
      201:
        description: Participant match created successfully
      400:
        description: Invalid input data
    """
    participant1 = Participant.query.get_or_404(participant_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data.get('participant2_id'):
        return jsonify({'error': 'Participant2 ID is required'}), 400
    
    participant2 = Participant.query.get(data['participant2_id'])
    if not participant2:
        return jsonify({'error': 'Participant2 not found'}), 404
    
    if participant_id == data['participant2_id']:
        return jsonify({'error': 'Cannot match participant with themselves'}), 400
    
    # Check if participants are in the same event
    if participant1.event_id != participant2.event_id:
        return jsonify({'error': 'Participants must be in the same event'}), 400
    
    # Check if match already exists
    existing = ParticipantMatch.query.filter(
        ((ParticipantMatch.id_p1 == participant_id) & (ParticipantMatch.id_p2 == data['participant2_id'])) |
        ((ParticipantMatch.id_p1 == data['participant2_id']) & (ParticipantMatch.id_p2 == participant_id))
    ).first()
    
    if existing:
        return jsonify({'error': 'Match already exists between these participants'}), 400
    
    try:
        match = ParticipantMatch(
            id_p1=participant_id,
            id_p2=data['participant2_id'],
            topic_to_talk=data.get('topic_to_talk')
        )
        
        db.session.add(match)
        db.session.commit()
        
        return jsonify({
            'message': 'Participant match created successfully',
            'match': {
                'id': match.id,
                'participant1_id': match.id_p1,
                'participant2_id': match.id_p2,
                'topic_to_talk': match.topic_to_talk
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@participant_bp.route("/<int:participant_id>/matches/<int:match_id>", methods=["DELETE"])
def delete_participant_match(participant_id, match_id):
    """
    Delete participant match
    ---
    parameters:
      - name: participant_id
        in: path
        type: integer
        required: true
      - name: match_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Participant match deleted successfully
      404:
        description: Match not found
    """
    match = ParticipantMatch.query.filter_by(id=match_id).filter(
        (ParticipantMatch.id_p1 == participant_id) | 
        (ParticipantMatch.id_p2 == participant_id)
    ).first()
    
    if not match:
        return jsonify({'error': 'Match not found'}), 404
    
    try:
        db.session.delete(match)
        db.session.commit()
        
        return jsonify({'message': 'Participant match deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
