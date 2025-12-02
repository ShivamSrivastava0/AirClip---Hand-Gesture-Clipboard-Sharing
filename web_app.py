# web_app.py
from flask import Flask, render_template, send_from_directory
from flask_socketio import SocketIO, emit
import os

app = Flask(__name__, template_folder="ui/templates", static_folder="ui/static")
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# deliver receiver UI
@app.route("/")
def index():
    return render_template("receiver.html")

# static files served via Flask static path by default
# socket events from backend will call these
def emit_pasted_text(text, path=None):
    payload = {"text": text, "path": path}
    socketio.emit('pasted_text', payload)

def emit_pasted_image(b64data, path=None):
    payload = {"data": b64data, "path": path}
    socketio.emit('pasted_image', payload)

@socketio.on('open_last_image')
def _open_image_handler(msg):
    # Optionally, backend can expose last image path to open; here we'll echo
    print("Browser requested open_last_image - not implemented in web_app (handled in main backend)")

def run_web(host="0.0.0.0", port=5002):
    # runs eventlet webserver
    socketio.run(app, host=host, port=port)
