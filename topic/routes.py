from flask import Blueprint, request, jsonify
from models import Topic, EventTopic, Event
from extensions import db

topic_bp = Blueprint("topic", __name__, url_prefix="/api/topics")

@topic_bp.route("/", methods=["GET"])
def get_topics():
    """
    Get all topics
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
      - name: parent_id
        in: query
        type: integer
        required: false
        description: Filter by parent topic ID
    responses:
      200:
        description: List of topics
    """
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    parent_id = request.args.get('parent_id', type=int)
    
    query = Topic.query
    
    if parent_id is not None:
        query = query.filter(Topic.parent_id == parent_id)
    
    topics = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'topics': [{
            'id': topic.id,
            'topic': topic.topic,
            'parent_id': topic.parent_id,
            'parent_topic': topic.parent.topic if topic.parent else None
        } for topic in topics.items],
        'total': topics.total,
        'pages': topics.pages,
        'current_page': page
    })

@topic_bp.route("/<int:topic_id>", methods=["GET"])
def get_topic(topic_id):
    """
    Get topic by ID
    ---
    parameters:
      - name: topic_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Topic details
      404:
        description: Topic not found
    """
    topic = Topic.query.get_or_404(topic_id)
    
    # Get child topics
    children = Topic.query.filter_by(parent_id=topic_id).all()
    
    # Get events using this topic
    events = db.session.query(Event).join(EventTopic).filter(
        EventTopic.topic_id == topic_id
    ).all()
    
    return jsonify({
        'id': topic.id,
        'topic': topic.topic,
        'parent_id': topic.parent_id,
        'parent_topic': topic.parent.topic if topic.parent else None,
        'children': [{'id': child.id, 'topic': child.topic} for child in children],
        'events': [{'id': event.id, 'name': event.name} for event in events]
    })

@topic_bp.route("/", methods=["POST"])
def create_topic():
    """
    Create new topic
    ---
    parameters:
      - name: topic
        in: formData
        type: string
        required: true
      - name: parent_id
        in: formData
        type: integer
        required: false
    responses:
      201:
        description: Topic created successfully
      400:
        description: Invalid input data
    """
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    if not data.get('topic'):
        return jsonify({'error': 'Topic name is required'}), 400
    
    # Validate parent_id if provided
    if data.get('parent_id'):
        parent = Topic.query.get(data['parent_id'])
        if not parent:
            return jsonify({'error': 'Parent topic not found'}), 404
    
    try:
        topic = Topic(
            topic=data['topic'],
            parent_id=data.get('parent_id')
        )
        
        db.session.add(topic)
        db.session.commit()
        
        return jsonify({
            'message': 'Topic created successfully',
            'topic': {
                'id': topic.id,
                'topic': topic.topic,
                'parent_id': topic.parent_id
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topic_bp.route("/<int:topic_id>", methods=["PUT"])
def update_topic(topic_id):
    """
    Update topic
    ---
    parameters:
      - name: topic_id
        in: path
        type: integer
        required: true
      - name: topic
        in: formData
        type: string
        required: false
      - name: parent_id
        in: formData
        type: integer
        required: false
    responses:
      200:
        description: Topic updated successfully
      404:
        description: Topic not found
    """
    topic = Topic.query.get_or_404(topic_id)
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()
    
    try:
        if 'topic' in data:
            topic.topic = data['topic']
        
        if 'parent_id' in data:
            if data['parent_id']:
                parent = Topic.query.get(data['parent_id'])
                if not parent:
                    return jsonify({'error': 'Parent topic not found'}), 404
                # Prevent circular reference
                if data['parent_id'] == topic_id:
                    return jsonify({'error': 'Topic cannot be its own parent'}), 400
            topic.parent_id = data['parent_id']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Topic updated successfully',
            'topic': {
                'id': topic.id,
                'topic': topic.topic,
                'parent_id': topic.parent_id
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topic_bp.route("/<int:topic_id>", methods=["DELETE"])
def delete_topic(topic_id):
    """
    Delete topic
    ---
    parameters:
      - name: topic_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Topic deleted successfully
      404:
        description: Topic not found
      400:
        description: Cannot delete topic with children or events
    """
    topic = Topic.query.get_or_404(topic_id)
    
    # Check if topic has children
    children = Topic.query.filter_by(parent_id=topic_id).first()
    if children:
        return jsonify({'error': 'Cannot delete topic with child topics'}), 400
    
    # Check if topic is used in events
    event_topic = EventTopic.query.filter_by(topic_id=topic_id).first()
    if event_topic:
        return jsonify({'error': 'Cannot delete topic that is used in events'}), 400
    
    try:
        db.session.delete(topic)
        db.session.commit()
        
        return jsonify({'message': 'Topic deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@topic_bp.route("/<int:topic_id>/children", methods=["GET"])
def get_topic_children(topic_id):
    """
    Get child topics
    ---
    parameters:
      - name: topic_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Child topics
      404:
        description: Topic not found
    """
    topic = Topic.query.get_or_404(topic_id)
    children = Topic.query.filter_by(parent_id=topic_id).all()
    
    return jsonify({
        'parent_topic': {
            'id': topic.id,
            'topic': topic.topic
        },
        'children': [{
            'id': child.id,
            'topic': child.topic,
            'parent_id': child.parent_id
        } for child in children]
    })

@topic_bp.route("/<int:topic_id>/events", methods=["GET"])
def get_topic_events(topic_id):
    """
    Get events using this topic
    ---
    parameters:
      - name: topic_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Events using this topic
      404:
        description: Topic not found
    """
    topic = Topic.query.get_or_404(topic_id)
    events = db.session.query(Event).join(EventTopic).filter(
        EventTopic.topic_id == topic_id
    ).all()
    
    return jsonify({
        'topic': {
            'id': topic.id,
            'topic': topic.topic
        },
        'events': [{
            'id': event.id,
            'name': event.name,
            'event_time': event.event_time.isoformat() if event.event_time else None
        } for event in events]
    })
