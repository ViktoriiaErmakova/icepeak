from flask import Blueprint, request, jsonify
from models import Event, EventType
from extensions import db

event_bp = Blueprint("event", __name__, url_prefix="/event")

@event_bp.route("/", methods=["GET"])
def get_events():
    """
    Получить список событий (legacy endpoint)
    ---
    responses:
      200:
        description: Список событий
    """
    events = Event.query.limit(10).all()
    return jsonify([{
        'id': event.id,
        'title': event.name,
        'event_time': event.event_time.isoformat() if event.event_time else None
    } for event in events])

@event_bp.route("/", methods=["POST"])
def create_event():
    """
    Создать событие (legacy endpoint)
    ---
    parameters:
      - name: title
        in: formData
        type: string
        required: true
    responses:
      201:
        description: Событие создано
    """
    title = request.form.get("title")
    if not title:
        return jsonify({"error": "Title required"}), 400
    
    try:
        event = Event(name=title)
        db.session.add(event)
        db.session.commit()
        
        return jsonify({
            'id': event.id,
            'title': event.name
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
