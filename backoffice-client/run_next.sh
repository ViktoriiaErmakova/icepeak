#!/bin/bash
set -e

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$APP_DIR"

# Убиваем старый процесс Next.js (если есть)
pkill -f "next start" || true

# Устанавливаем зависимости (devDependencies включительно)
npm ci --include=dev

# Стартуем Next.js на 0.0.0.0:3000
nohup npx next start -H 0.0.0.0 -p 3000 > next.log 2>&1 &
echo "Next.js запущен на http://0.0.0.0:3000"
