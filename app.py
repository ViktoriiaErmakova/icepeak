from flask import Flask
from config import Config
from extensions import db, swagger
from auth.routes import auth_bp
from event.routes import event_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    swagger.init_app(app)

    # Регистрируем неймспейсы
    app.register_blueprint(auth_bp)
    app.register_blueprint(event_bp)

    @app.route("/")
    def index():
        return {"message": "Flask API running"}

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
