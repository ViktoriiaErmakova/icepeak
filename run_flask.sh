#!/bin/bash
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$APP_DIR"

# Создаём виртуальное окружение, если нет
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi

# Активируем venv
source venv/bin/activate

# Обновляем pip и ставим зависимости
pip install --upgrade pip
pip install -r requirements.txt

# Убиваем старый процесс Flask (если был)
pkill -f "flask run" || true

# Запускаем Flask на 0.0.0.0:5003
nohup flask run --host=0.0.0.0 --port=5003 > flask.log 2>&1 &
echo "Flask запущен на http://0.0.0.0:5003"
