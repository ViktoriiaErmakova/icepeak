from flask import Blueprint, request, jsonify
from models import db, ParticipantQuestion, ParticipantSocialNetwork, EventMapOfInterests
from datetime import datetime

event_map_bp = Blueprint("event_map", __name__, url_prefix="/event/map")

# -------------------
# EVENT_MAP_OF_INTERESTS
# -------------------

@event_map_bp.route("/", methods=["POST"])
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


@event_map_bp.route("//<int:id>", methods=["GET"])
def get_event_map(id):
    """
    Get event map of interests
    ---
    tags:
      - EventMapOfInterests
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Map of interests
    """
    mi = EventMapOfInterests.query.get_or_404(id)
    return jsonify({
        "id": mi.id,
        "event_id": mi.event_id,
        "revision": mi.revision,
        "map_of_interest": mi.map_of_interest
    })


@event_map_bp.route("//<int:id>", methods=["PUT"])
def update_event_map(id):
    """
    Update event map of interests
    ---
    tags:
      - EventMapOfInterests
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
            revision:
              type: integer
            map_of_interest:
              type: object
              example: {"topic1": 15, "topic2": 8}
    responses:
      200:
        description: Updated successfully
    """
    mi = EventMapOfInterests.query.get_or_404(id)
    data = request.get_json()
    if "revision" in data:
        mi.revision = data["revision"]
    if "map_of_interest" in data:
        mi.map_of_interest = data["map_of_interest"]
    db.session.commit()
    return jsonify({"message": "Updated"})


@event_map_bp.route("//<int:id>", methods=["DELETE"])
def delete_event_map(id):
    """
    Delete event map of interests
    ---
    tags:
      - EventMapOfInterests
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      204:
        description: Deleted
    """
    mi = EventMapOfInterests.query.get_or_404(id)
    db.session.delete(mi)
    db.session.commit()
    return "", 204
