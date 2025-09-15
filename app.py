from flask import Flask, request, jsonify
from flasgger import Swagger
from config import Config
from models import db, User

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    Swagger(app)

    @app.route('/users', methods=['GET'])
    def get_users():
        """
        Получение списка пользователей
        ---
        responses:
          200:
            description: Список пользователей
            schema:
              type: array
              items:
                properties:
                  id:
                    type: integer
                  name:
                    type: string
        """
        users = User.query.all()
        return jsonify([u.to_dict() for u in users])

    @app.route('/users', methods=['POST'])
    def add_user():
        """
        Добавить пользователя
        ---
        parameters:
          - name: name
            in: formData
            type: string
            required: true
        responses:
          201:
            description: Пользователь создан
        """
        name = request.form.get("name")
        if not name:
            return jsonify({"error": "Name is required"}), 400
        user = User(name=name)
        db.session.add(user)
        db.session.commit()
        return jsonify(user.to_dict()), 201

    return app


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()  # создаст таблицы при первом запуске
    app.run(debug=True)
