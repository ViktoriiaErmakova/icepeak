from flask import Blueprint, request, jsonify
from sqlalchemy import desc
from models import Event, EventType, EventTopic, Topic, EventPoint
from extensions import db
from datetime import datetime

event_crud_bp = Blueprint("event_crud", __name__, url_prefix="/api/events")

@event_crud_bp.route("/", methods=["GET"])
def get_events():
    """
    Get all events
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
      - name: type_id
        in: query
        type: integer
        required: false
    responses:
      200:
        description: List of events
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    type_id = request.args.get('type_id', type=int)
    
    query = Event.query.order_by(desc(Event.id))
    if type_id:
        query = query.filter(Event.type_id == type_id)
    
    events = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'events': [{
            'id': event.id,
            'name': event.name,
            'event_time': event.event_time.isoformat() if event.event_time else None,
            'type_id': event.type_id,
            'type_name': event.event_type.name if event.event_type else None
        } for event in events.items],
        'total': events.total,
        'pages': events.pages,
        'current_page': page
    })

@event_crud_bp.route("/<int:event_id>", methods=["GET"])
def get_event(event_id):
    """
    Get event by ID
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Event details
      404:
        description: Event not found
    """
    event = Event.query.get_or_404(event_id)
    
    # Get event topics
    topics = db.session.query(Topic).join(EventTopic).filter(
        EventTopic.event_id == event_id
    ).order_by(desc(Topic.id)).all()
    
    # Get event points
    points = EventPoint.query.filter_by(event_id=event_id).all()
    
    return jsonify({
        'id': event.id,
        'name': event.name,
        'event_time': event.event_time.isoformat() if event.event_time else None,
        'type_id': event.type_id,
        'type_name': event.event_type.name if event.event_type else None,
        'topics': [{'id': topic.id, 'topic': topic.topic} for topic in topics],
        'points': [{'id': point.id, 'name': point.name} for point in points]
    })

@event_crud_bp.route("/", methods=["POST"])
def create_event():
    """
    Create new event
    ---
    summary: Create new event
    description: Create a new event with the provided details
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - event_time
          properties:
            name:
              type: string
              description: Event name
            event_time:
              type: string
              description: ISO format datetime string (e.g. 2025-09-16T18:00:00Z)
            type_id:
              type: integer
              description: Event type ID
            topics:
              type: array
              items:
                type: integer
              description: List of topic IDs
    responses:
      201:
        description: Event created successfully
        schema:
          type: object
          properties:
            message:
              type: string
            event:
              type: object
              properties:
                id:
                  type: integer
                name:
                  type: string
                event_time:
                  type: string
                type_id:
                  type: integer
      400:
        description: Invalid input data
        schema:
          type: object
          properties:
            error:
              type: string
    """
    data = request.get_json()

    if not data or not data.get("name") or not data.get("event_time"):
        return jsonify({"error": "Name and event_time are required"}), 400

    try:
        # Parse datetime
        event_time = datetime.fromisoformat(data["event_time"].replace("Z", "+00:00"))

        event = Event(
            name=data["name"],
            event_time=event_time,
            type_id=data.get("type_id"),
        )

        db.session.add(event)
        db.session.flush()  # Get the event ID

        # Add topics if provided
        topics = data.get("topics", [])
        if isinstance(topics, list):
            for topic_id in topics:
                if Topic.query.get(topic_id):
                    event_topic = EventTopic(event_id=event.id, topic_id=topic_id)
                    db.session.add(event_topic)

        db.session.commit()

        return jsonify(
            {
                "message": "Event created successfully",
                "event": {
                    "id": event.id,
                    "name": event.name,
                    "event_time": event.event_time.isoformat(),
                    "type_id": event.type_id,
                },
            }
        ), 201

    except ValueError as e:
        return jsonify({"error": f"Invalid datetime format: {str(e)}"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@event_crud_bp.route("/<int:event_id>", methods=["PUT"])
def update_event(event_id):
    """
    Update event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
      - name: name
        in: formData
        type: string
        required: false
      - name: event_time
        in: formData
        type: string
        required: false
      - name: type_id
        in: formData
        type: integer
        required: false
    responses:
      200:
        description: Event updated successfully
      404:
        description: Event not found
    """
    event = Event.query.get_or_404(event_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    try:
        if 'name' in data:
            event.name = data['name']
        
        if 'event_time' in data:
            event.event_time = datetime.fromisoformat(data['event_time'].replace('Z', '+00:00'))
        
        if 'type_id' in data:
            event.type_id = data['type_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Event updated successfully',
            'event': {
                'id': event.id,
                'name': event.name,
                'event_time': event.event_time.isoformat(),
                'type_id': event.type_id
            }
        })
        
    except ValueError as e:
        return jsonify({'error': f'Invalid datetime format: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@event_crud_bp.route("/<int:event_id>", methods=["DELETE"])
def delete_event(event_id):
    """
    Delete event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Event deleted successfully
      404:
        description: Event not found
    """
    event = Event.query.get_or_404(event_id)
    
    try:
        # Delete related records first
        EventTopic.query.filter_by(event_id=event_id).delete()
        EventPoint.query.filter_by(event_id=event_id).delete()
        
        db.session.delete(event)
        db.session.commit()
        
        return jsonify({'message': 'Event deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@event_crud_bp.route("/<int:event_id>/topics", methods=["POST"])
def add_event_topic(event_id):
    """
    Add topic to event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
      - name: topic_id
        in: formData
        type: integer
        required: true
    responses:
      201:
        description: Topic added to event
      400:
        description: Invalid input data
    """
    event = Event.query.get_or_404(event_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('topic_id'):
        return jsonify({'error': 'Topic ID is required'}), 400
    
    try:
        topic_id = int(data['topic_id'])
    except (ValueError, TypeError):
        return jsonify({'error': 'Topic ID must be a valid integer'}), 400
    
    topic = Topic.query.get(topic_id)
    if not topic:
        return jsonify({'error': 'Topic not found'}), 404
    
    # Check if topic is already assigned
    existing = EventTopic.query.filter_by(
        event_id=event_id,
        topic_id=topic_id
    ).first()
    
    if existing:
        return jsonify({'error': 'Topic already assigned to event'}), 400
    
    try:
        event_topic = EventTopic(event_id=event_id, topic_id=topic_id)
        db.session.add(event_topic)
        db.session.commit()
        
        return jsonify({'message': 'Topic added to event successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@event_crud_bp.route("/<int:event_id>/topics/<int:topic_id>", methods=["DELETE"])
def remove_event_topic(event_id, topic_id):
    """
    Remove topic from event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
      - name: topic_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Topic removed from event
      404:
        description: Event or topic not found
    """
    event = Event.query.get_or_404(event_id)
    topic = Topic.query.get_or_404(topic_id)
    
    event_topic = EventTopic.query.filter_by(
        event_id=event_id, 
        topic_id=topic_id
    ).first()
    
    if not event_topic:
        return jsonify({'error': 'Topic not assigned to this event'}), 404
    
    try:
        db.session.delete(event_topic)
        db.session.commit()
        
        return jsonify({'message': 'Topic removed from event successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@event_crud_bp.route("/<int:event_id>/points", methods=["POST"])
def add_event_point(event_id):
    """
    Add point to event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
      - name: name
        in: formData
        type: string
        required: true
    responses:
      201:
        description: Point added to event
      400:
        description: Invalid input data
    """
    event = Event.query.get_or_404(event_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Point name is required'}), 400
    
    try:
        point = EventPoint(event_id=event_id, name=data['name'])
        db.session.add(point)
        db.session.commit()
        
        return jsonify({
            'message': 'Point added to event successfully',
            'point': {'id': point.id, 'name': point.name}
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@event_crud_bp.route("/<int:event_id>/points/<int:point_id>", methods=["DELETE"])
def remove_event_point(event_id, point_id):
    """
    Remove point from event
    ---
    parameters:
      - name: event_id
        in: path
        type: integer
        required: true
      - name: point_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Point removed from event
      404:
        description: Event or point not found
    """
    event = Event.query.get_or_404(event_id)
    point = EventPoint.query.filter_by(id=point_id, event_id=event_id).first()
    
    if not point:
        return jsonify({'error': 'Point not found for this event'}), 404
    
    try:
        db.session.delete(point)
        db.session.commit()
        
        return jsonify({'message': 'Point removed from event successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
