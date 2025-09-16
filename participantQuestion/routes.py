from flask import Blueprint, request, jsonify
from models import db, ParticipantQuestion, ParticipantSocialNetwork, EventMapOfInterests
from datetime import datetime

participant_question_bp = Blueprint("participant_questions", __name__, url_prefix="/participant/questions")

# -------------------
# PARTICIPANT_QUESTION
# -------------------

@participant_question_bp.route("/", methods=["POST"])
def create_participant_question():
    """
    Create a new participant question
    ---
    tags:
      - ParticipantQuestion
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [participant_id]
          properties:
            participant_id:
              type: integer
            chat_with_participant:
              type: object
              example: {"q": "How are you?", "a": "Good"}
            array_of_topics:
              type: array
              items:
                type: string
    responses:
      201:
        description: Participant question created
    """
    data = request.get_json()
    pq = ParticipantQuestion(
        participant_id=data["participant_id"],
        chat_with_participant=data.get("chat_with_participant"),
        array_of_topics=data.get("array_of_topics"),
    )
    db.session.add(pq)
    db.session.commit()
    return jsonify({"id": pq.id}), 201


@participant_question_bp.route("//<int:id>", methods=["GET"])
def get_participant_question(id):
    """
    Get participant question by ID
    ---
    tags:
      - ParticipantQuestion
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Participant question data
    """
    pq = ParticipantQuestion.query.get_or_404(id)
    return jsonify({
        "id": pq.id,
        "participant_id": pq.participant_id,
        "chat_with_participant": pq.chat_with_participant,
        "array_of_topics": pq.array_of_topics
    })


@participant_question_bp.route("//<int:id>", methods=["PUT"])
def update_participant_question(id):
    """
    Update participant question
    ---
    tags:
      - ParticipantQuestion
    parameters:
      - name: id
        in: path
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            chat_with_participant:
              type: object
            array_of_topics:
              type: array
              items:
                type: string
    responses:
      200:
        description: Updated successfully
    """
    pq = ParticipantQuestion.query.get_or_404(id)
    data = request.get_json()
    if "chat_with_participant" in data:
        pq.chat_with_participant = data["chat_with_participant"]
    if "array_of_topics" in data:
        pq.array_of_topics = data["array_of_topics"]
    db.session.commit()
    return jsonify({"message": "Updated"})


@participant_question_bp.route("//<int:id>", methods=["DELETE"])
def delete_participant_question(id):
    """
    Delete participant question
    ---
    tags:
      - ParticipantQuestion
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      204:
        description: Deleted
    """
    pq = ParticipantQuestion.query.get_or_404(id)
    db.session.delete(pq)
    db.session.commit()
    return "", 204


# -------------------
# PARTICIPANT_SOCIAL_NETWORK
# -------------------

@participant_question_bp.route("/participant-social", methods=["POST"])
def create_participant_social():
    """
    Create participant social network record
    ---
    tags:
      - ParticipantSocialNetwork
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [participant_id]
          properties:
            participant_id:
              type: integer
            data:
              type: string
              description: XML string
    responses:
      201:
        description: Created
    """
    data = request.get_json()
    sn = ParticipantSocialNetwork(
        participant_id=data["participant_id"],
        data=data.get("data"),
    )
    db.session.add(sn)
    db.session.commit()
    return jsonify({"id": sn.id}), 201


# аналогично GET / PUT / DELETE для participant_social_network
# -------------------
# EVENT_MAP_OF_INTERESTS
# -------------------

@participant_question_bp.route("/event-maps", methods=["POST"])
def create_event_map():
    """
    Create new map of interests for event
    ---
    tags:
      - EventMapOfInterests
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [event_id, revision]
          properties:
            event_id:
              type: integer
            revision:
              type: integer
            map_of_interest:
              type: object
              example: {"topic1": 10, "topic2": 5}
    responses:
      201:
        description: Created
    """
    data = request.get_json()
    mi = EventMapOfInterests(
        event_id=data["event_id"],
        revision=data.get("revision", 1),
        map_of_interest=data.get("map_of_interest"),
    )
    db.session.add(mi)
    db.session.commit()
    return jsonify({"id": mi.id}), 201
