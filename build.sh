#!/usr/bin/env bash
# Render "Build Command": ./build.sh
set -o errexit

if [ -n "$RENDER" ] && [ -z "$DATABASE_URL" ]; then
  echo "=================================================================="
  echo " DIQQAT: DATABASE_URL yo'q. Sayt vaqtinchalik SQLite ishlatadi, shuning"
  echo " uchun foydalanuvchilar va ma'lumotlar har restartda yo'qoladi!"
  echo " Render'da PostgreSQL yarating va uni DATABASE_URL sifatida ulang."
  echo "=================================================================="
fi

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed_missions
python manage.py seed_duas
