"""
Example AI Routes - Commented out for reference
Uncomment and modify as needed for future AI integration
"""

# from flask import Blueprint, request, jsonify
# from ai_service import ai_service
# from models import EventType, Topic, Event, EventTopic, db
# from datetime import datetime
# import json

# ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

# @ai_bp.route("/analyze-event-types", methods=["GET"])
# def analyze_event_types():
#     """
#     Analyze event types using AI
#     """
#     try:
#         # Get all event types
#         event_types = EventType.query.all()
#         event_types_data = [{"id": et.id, "name": et.name} for et in event_types]
        
#         # Generate AI analysis
#         analysis = ai_service.generate_event_analysis(event_types_data)
        
#         return jsonify({
#             "analysis": analysis,
#             "event_types": event_types_data
#         }), 200
        
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# @ai_bp.route("/generate-topics", methods=["POST"])
# def generate_topics():
#     """
#     Generate AI-suggested topics for an event
#     """
#     try:
#         data = request.get_json()
#         event_name = data.get('event_name')
#         event_type_ids = data.get('event_type_ids', [])
        
#         if not event_name:
#             return jsonify({"error": "Event name is required"}), 400
        
#         # Get event types
#         event_types = []
#         if event_type_ids:
#             event_types = EventType.query.filter(EventType.id.in_(event_type_ids)).all()
#         else:
#             event_types = EventType.query.all()
        
#         event_types_data = [{"id": et.id, "name": et.name} for et in event_types]
        
#         # Generate topics
#         topics = ai_service.generate_topics_for_event(event_name, event_types_data)
        
#         return jsonify({
#             "topics": topics,
#             "event_types_used": event_types_data
#         }), 200
        
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500

# @ai_bp.route("/create-event-with-ai", methods=["POST"])
# def create_event_with_ai():
#     """
#     Create event with AI-generated topics
#     """
#     try:
#         data = request.get_json()
        
#         if not data or not data.get("name") or not data.get("event_time"):
#             return jsonify({"error": "Name and event_time are required"}), 400
        
#         # Parse datetime
#         event_time = datetime.fromisoformat(data["event_time"].replace("Z", "+00:00"))
        
#         # Create event
#         event = Event(
#             name=data["name"],
#             event_time=event_time,
#             type_id=data.get("type_id"),
#         )
        
#         db.session.add(event)
#         db.session.flush()  # Get the event ID
        
#         ai_topics = []
#         if data.get("use_ai_topics", True):
#             # Get event types for AI analysis
#             event_types = []
#             if data.get("type_id"):
#                 event_type = EventType.query.get(data["type_id"])
#                 if event_type:
#                     event_types = [{"id": event_type.id, "name": event_type.name}]
#             else:
#                 event_types = EventType.query.all()
#                 event_types = [{"id": et.id, "name": et.name} for et in event_types]
            
#             # Generate AI topics
#             ai_topics = ai_service.generate_topics_for_event(data["name"], event_types)
            
#             # Create topics in database and link to event
#             for topic_name in ai_topics:
#                 # Check if topic already exists
#                 topic = Topic.query.filter_by(topic=topic_name).first()
#                 if not topic:
#                     topic = Topic(topic=topic_name)
#                     db.session.add(topic)
#                     db.session.flush()
                
#                 # Link topic to event
#                 event_topic = EventTopic(event_id=event.id, topic_id=topic.id)
#                 db.session.add(event_topic)
        
#         db.session.commit()
        
#         return jsonify({
#             "message": "Event created successfully with AI topics",
#             "event": {
#                 "id": event.id,
#                 "name": event.name,
#                 "event_time": event.event_time.isoformat(),
#                 "type_id": event.type_id,
#             },
#             "ai_topics": ai_topics
#         }), 201
        
#     except ValueError as e:
#         return jsonify({"error": f"Invalid datetime format: {str(e)}"}), 400
#     except Exception as e:
#         db.session.rollback()
#         return jsonify({"error": str(e)}), 500

# @ai_bp.route("/event-insights", methods=["POST"])
# def get_event_insights():
#     """
#     Get comprehensive AI insights for an event
#     """
#     try:
#         data = request.get_json()
#         event_data = data.get('event_data', {})
        
#         if not event_data.get('name'):
#             return jsonify({"error": "Event name is required"}), 400
        
#         # Get event types
#         event_types = []
#         if event_data.get('type_id'):
#             event_type = EventType.query.get(event_data['type_id'])
#             if event_type:
#                 event_types = [{"id": event_type.id, "name": event_type.name}]
#         else:
#             event_types = EventType.query.all()
#             event_types = [{"id": et.id, "name": et.name} for et in event_types]
        
#         # Generate insights
#         insights = ai_service.generate_event_insights(event_data, event_types)
        
#         return jsonify({
#             "insights": insights,
#             "event_data": event_data
#         }), 200
        
#     except Exception as e:
#         return jsonify({"error": str(e)}), 500
