from flask import Blueprint, request, jsonify
from models import db, ParticipantQuestion, ParticipantSocialNetwork, EventMapOfInterests
from datetime import datetime

participant_social_bp = Blueprint("participant_social", __name__, url_prefix="/participant/social")

# -------------------
# PARTICIPANT_SOCIAL_NETWORK
# -------------------

@participant_social_bp.route("/", methods=["POST"])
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


@participant_social_bp.route("//<int:id>", methods=["GET"])
def get_participant_social(id):
    """
    Get participant social network record
    ---
    tags:
      - ParticipantSocialNetwork
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Social network record
    """
    sn = ParticipantSocialNetwork.query.get_or_404(id)
    return jsonify({
        "id": sn.id,
        "participant_id": sn.participant_id,
        "data": sn.data
    })


@participant_social_bp.route("//<int:id>", methods=["PUT"])
def update_participant_social(id):
    """
    Update participant social network record
    ---
    tags:
      - ParticipantSocialNetwork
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
            data:
              type: string
              description: XML string
    responses:
      200:
        description: Updated successfully
    """
    sn = ParticipantSocialNetwork.query.get_or_404(id)
    data = request.get_json()
    if "data" in data:
        sn.data = data["data"]
    db.session.commit()
    return jsonify({"message": "Updated"})


@participant_social_bp.route("//<int:id>", methods=["DELETE"])
def delete_participant_social(id):
    """
    Delete participant social network record
    ---
    tags:
      - ParticipantSocialNetwork
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      204:
        description: Deleted
    """
    sn = ParticipantSocialNetwork.query.get_or_404(id)
    db.session.delete(sn)
    db.session.commit()
    return "", 204