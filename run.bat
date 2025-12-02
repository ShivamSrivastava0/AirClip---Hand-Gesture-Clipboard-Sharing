@echo off
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
python sender_receiver.py
pause
