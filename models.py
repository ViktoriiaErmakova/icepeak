from extensions import db
from sqlalchemy.dialects.postgresql import JSON, ARRAY

class UserStatus(db.Model):
    __tablename__ = "user_status"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    status = db.Column(db.Integer, db.ForeignKey("user_status.id"))
    dialog_id = db.Column(db.String(100))
    name = db.Column(db.String(100))
    linkedin_url = db.Column(db.String(500))
    interests = db.Column(JSON)
    topic_descriptions = db.Column(JSON)
    social_media_description = db.Column(db.Text)
    participant_data = db.Column(JSON)
    
    # Relationships
    user_status = db.relationship("UserStatus", backref="users")
    roles = db.relationship("Role", secondary="user_roles", backref="users")


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, unique=True)


class UserRole(db.Model):
    __tablename__ = "user_roles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    role_id = db.Column(db.Integer, db.ForeignKey("roles.id"))
    active = db.Column(db.Boolean, default=True)


class EventType(db.Model):
    __tablename__ = "event_type"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)


class Event(db.Model):
    __tablename__ = "event"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    event_time = db.Column(db.DateTime, nullable=False)
    type_id = db.Column(db.Integer, db.ForeignKey("event_type.id"))
    
    # Relationship
    event_type = db.relationship("EventType", backref="events")


class Topic(db.Model):
    __tablename__ = "topic"

    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(200), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey("topic.id"), nullable=True)
    
    # Self-referential relationship
    parent = db.relationship("Topic", remote_side=[id], backref="children")


class EventTopic(db.Model):
    __tablename__ = "event_topic"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    topic_id = db.Column(db.Integer, db.ForeignKey("topic.id"))


class EventPoint(db.Model):
    __tablename__ = "event_points"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    name = db.Column(db.String(200), nullable=False)


class ParticipantStatus(db.Model):
    __tablename__ = "participant_status"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)


class Participant(db.Model):
    __tablename__ = "participant"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"))
    status_id = db.Column(db.Integer, db.ForeignKey("participant_status.id"))
    
    # Relationships
    user = db.relationship("User", backref="participations")
    event = db.relationship("Event", backref="participants")
    status = db.relationship("ParticipantStatus", backref="participants")


class ParticipantMatch(db.Model):
    __tablename__ = "participant_match"

    id = db.Column(db.Integer, primary_key=True)
    id_p1 = db.Column(db.Integer, db.ForeignKey("participant.id"))
    id_p2 = db.Column(db.Integer, db.ForeignKey("participant.id"))
    topic_to_talk = db.Column(db.String(200))


class ParticipantData(db.Model):
    __tablename__ = "participant_data"

    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey("participant.id"))
    chat_data_json = db.Column(db.Text)

class ParticipantQuestion(db.Model):
    __tablename__ = "participant_question"

    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey("participant.id"), nullable=False)
    chat_with_participant = db.Column(JSON, nullable=True)
    array_of_topics = db.Column(ARRAY(db.String), nullable=True)

    participant = db.relationship("Participant", backref="questions")


class ParticipantSocialNetwork(db.Model):
    __tablename__ = "participant_social_network"

    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey("participant.id"), nullable=False)
    data = db.Column(db.Text, nullable=True)  # XML хранить как TEXT

    participant = db.relationship("Participant", backref="social_networks")


class EventMapOfInterests(db.Model):
    __tablename__ = "event_map_of_interests"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("event.id"), nullable=False)
    revision = db.Column(db.Integer, nullable=False, default=1)
    map_of_interest = db.Column(JSON, nullable=True)

    event = db.relationship("Event", backref="maps_of_interest")
