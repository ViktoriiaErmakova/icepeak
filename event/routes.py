from flask import Blueprint, request, jsonify

event_bp = Blueprint("event", __name__, url_prefix="/event")

# Пример: список событий (пока без БД)
EVENTS = []

@event_bp.route("/", methods=["GET"])
def get_events():
    """
    Получить список событий
    ---
    responses:
      200:
        description: Список событий
    """
    return jsonify(EVENTS)

@event_bp.route("/", methods=["POST"])
def create_event():
    """
    Создать событие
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
    event = {"id": len(EVENTS) + 1, "title": title}
    EVENTS.append(event)
    return jsonify(event), 201
