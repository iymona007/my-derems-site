@echo off
cd /d %~dp0
if not exist venv ( python -m venv venv )
call venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_missions
python manage.py runserver
