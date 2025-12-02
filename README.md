# AirClip - Hand Gesture Clipboard Sharing

Control your clipboard across devices using hand gestures. Send and receive text/images via gesture detection and network discovery.

## Features

- **Hand Gesture Detection**: Recognizes copy/paste gestures via webcam
- **Network Discovery**: Automatically finds receivers on LAN
- **Cross-Device Sharing**: Send text & images between devices
- **Web UI**: Optional Flask-based web interface for receivers
- **Clipboard Integration**: Automatic clipboard read/write
- **Image Support**: Capture and share camera frames or clipboard images

## Installation

### Requirements
- Python 3.8+
- Webcam
- LAN connection for network sharing

### Setup

```bash
git clone https://github.com/ShivamSrivastava0/AirClip.git
cd AirClip
pip install -r requirements.txt
```

## Usage

### Start as Receiver (listening for incoming data)
```bash
python sender_receiver.py receiver
```
- Listens on TCP port 5001
- Web UI available at http://localhost:5002
- Responds to sender discovery requests

### Start as Sender (discovering & sending to receivers)
```bash
python sender_receiver.py sender
```
- Auto-discovers receivers on LAN
- Or specify target: `python sender_receiver.py sender --target 192.168.1.100`

### Gestures
- **Copy Gesture**: Send clipboard text or camera frame
- **Paste Gesture**: Accept buffered incoming content
- File Transfer

## Project Structure

```
AirClip/
├── sender_receiver.py       # Main entry point
├── requirements.txt         # Dependencies
├── gestures/
│   ├── hand_tracking.py     # MediaPipe hand detection
│   └── gesture_utils.py     # Gesture classification (copy/paste)
├── network/
│   ├── server.py            # TCP server for receiving payloads
│   ├── client.py            # TCP client & UDP discovery
│   └── __init__.py
├── utils/
│   ├── clipboard.py         # Cross-platform clipboard operations
│   ├── image_utils.py       # Base64 encoding/decoding
│   └── __init__.py
├── ui/
│   ├── templates/
│   │   └── receiver.html    # Web UI HTML
│   └── static/
│       ├── styles.css       # Web UI styles
│       └── script.js        # Web UI client logic
├── web_app.py               # Flask app for web UI
└── README.md
```

## Configuration

### Ports
- **TCP_PORT = 5001**: Data transfer
- **UDP_DISCOVERY_PORT = 37020**: LAN discovery
- **WEB_PORT = 5002**: Web UI (receivers only)

### Network
- Uses UDP broadcast for automatic device discovery
- TCP for secure payload transfer
- Supports local network communication

## Dependencies

- `opencv-python`: Webcam & image processing
- `mediapipe`: Hand gesture detection
- `pyperclip`: Clipboard integration
- `flask`: Web UI backend
- `python-socketio`: Real-time web UI updates
- `pillow`: Image manipulation
- `readability-lxml`: Content extraction (optional)

## How It Works

1. **Receiver Mode**: Device starts TCP server, broadcasts its presence via UDP
2. **Sender Mode**: Discovers receivers on LAN via UDP broadcast
3. **Gesture Detection**: MediaPipe tracks hand landmarks in real-time
4. **Copy Gesture**: Sends clipboard text or camera frame to discovered receiver
5. **Paste Gesture**: Accepts buffered incoming content to local clipboard
6. **Web UI**: Real-time updates and payload history (receiver only)

## Troubleshooting

### "No module named 'cv2'"
```bash
pip install opencv-python
```

### Camera not opening
- Check if another app is using the camera
- Try a different USB port (if external camera)
- Verify camera permissions

### No receivers found
- Ensure devices are on same LAN
- Check firewall settings (ports 37020, 5001)
- Verify network connectivity with: `ipconfig`

### Clipboard operations failing
- Install platform-specific dependencies:
  - **Linux**: `sudo apt-get install xclip xsel`
  - **macOS**: Should work out of the box
  - **Windows**: Should work out of the box

## Development

### Run with debugging
```bash
python sender_receiver.py receiver --debug
```

### Testing components
- Hand tracking: `python -m gestures.hand_tracking`
- Network client: `python -m network.client`

## Windows Batch Files

- `run.bat`: Quick launcher
- `run.sh`: Linux/macOS launcher

## API Reference

### Main Entry Point
```python
python sender_receiver.py <role> [--target IP] [--web-port PORT]
```

- `role`: "sender" or "receiver"
- `--target`: IP address of receiver (sender only)
- `--web-port`: Web UI port (receiver only, default 5002)

## Future Enhancements

- [ ] Multiple receiver support
- [ ] File transfer
- [ ] Gesture customization
- [ ] Mobile app (iOS/Android)
- [ ] Database for history
- [ ] Encrypted transfers
- [ ] Voice commands
- [ ] Gesture recording/replay

## License

MIT License - feel free to use and modify

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to the branch
5. Open a Pull Request

## Support

For issues or questions:
- Check existing GitHub issues
- Create a new issue with details and error messages
- Include your OS, Python version, and network setup

## Author

GitHub: [@ShivamSrivastava0](https://github.com/ShivamSrivastava0)
