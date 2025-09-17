#!/bin/bash
source venv/bin/activate
export FLASK_APP=app.py
export FLASK_ENV=production  # или development, если нужно Swagger в dev режиме
nohup flask run --host=0.0.0.0 --port=5003 > flask.log 2>&1 &