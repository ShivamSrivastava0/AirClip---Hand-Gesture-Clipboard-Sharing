#!/usr/bin/env bash
# quick runner: sets venv and runs script
python -m venv venv || true
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python sender_receiver.py
