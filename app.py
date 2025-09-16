from flask import Flask, request
from config import Config
from extensions import db, migrate, swagger
from auth.routes import auth_bp
from event.routes import event_bp
from event.crud import event_crud_bp
from user.routes import user_bp
from topic.routes import topic_bp
from participant.routes import participant_bp
from participantSocial.routes import participant_social_bp
from admin.routes import admin_bp
from eventMaps.routes import event_map_bp
from participantQuestion.routes import participant_question_bp
from models import *  # so swagger can see models

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    swagger.init_app(app)   # ✅ important

    # register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(event_crud_bp)  # Main events API
    app.register_blueprint(event_bp)      
    app.register_blueprint(user_bp)
    app.register_blueprint(topic_bp)
    app.register_blueprint(participant_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(participant_social_bp)
    app.register_blueprint(event_map_bp)
    app.register_blueprint(participant_question_bp)

    @app.route("/")
    def index():
        return {"message": "Flask API running"}
    

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5003)
