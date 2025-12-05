# AirClip - Hand Gesture Clipboard Sharing

Control your clipboard across devices using hand gestures. Send and receive text and images via gesture detection and network discovery.

## 🎯 Features

- **Hand Gesture Detection**: Recognizes copy/paste gestures via webcam using MediaPipe
- **Network Discovery**: Automatically finds receivers on LAN via UDP broadcast
- **Cross-Device Sharing**: Send text & images between devices
- **Clipboard Integration**: Automatic clipboard read/write
- **Single File**: Everything consolidated in one `main.py` file
- **No Dependencies on UI Frameworks**: Uses OpenCV for display only

## 📋 Requirements

- Python 3.8+
- Webcam
- Local Network (for multi-device testing)

## 🚀 Installation

```bash
git clone https://github.com/ShivamSrivastava0/AirClip.git
cd AirClip
pip install -r requirements.txt
```

## 💻 Usage

### Start Receiver (Device 1)
```bash
python main.py receiver
```

**What happens:**
- ✅ Starts TCP server on port 5001
- ✅ Listens for discovery requests on UDP port 37020
- ✅ Opens camera feed window
- ✅ Ready to receive and paste content

### Start Sender (Device 2 or same device in another terminal)
```bash
python main.py sender
```

**What happens:**
- ✅ Auto-discovers receiver on network
- ✅ Opens camera feed window
- ✅ Ready to capture and send content

**Or specify target receiver:**
```bash
python main.py sender --target 192.168.1.100
```

## 🤚 Hand Gestures

### Copy Gesture (Sender)
- **Hand Shape:** Closed fist (0 fingers)
- **Action:** Sends clipboard text OR current camera frame
- **Debounce:** 2 second cooldown between actions

### Paste Gesture (Receiver)
- **Hand Shape:** Open palm (5 fingers visible)
- **Action:** Pastes buffered content to clipboard
- **Saves:** Text to `received/text/*.txt`, Images to `received/images/*.jpg`
- **Debounce:** 2 second cooldown between actions

## 📊 Project Structure

```
AirClip/
├── main.py              # Single consolidated file with all features
├── requirements.txt     # Python dependencies
├── README.md           # This file
├── received/           # Storage for received content
│   ├── text/          # Received text files
│   └── images/        # Received image files
└── .git/              # Git repository
```

## 🔧 How It Works

### Single Device Testing (2 Terminals)
1. **Terminal 1:** `python main.py receiver`
2. **Terminal 2:** `python main.py sender`
3. Make copy gesture in Sender window → text/image sends
4. Check Receiver console: `[receiver] Got text from ...`
5. Make paste gesture in Receiver window → content pasted to clipboard

### Multi-Device Testing
1. Device A: `python main.py receiver`
2. Device B: `python main.py sender` (auto-discovers Device A)
3. Make gestures to transfer content

## 📶 Network Ports

| Port | Protocol | Purpose |
|------|----------|---------|
| 5001 | TCP | Data transfer (payload) |
| 37020 | UDP | Device discovery broadcast |

## 🎮 Keyboard Controls

- **Q key** → Quit application
- **ESC key** → Quit application
- Close window → Stops app

## 📝 Console Output

### Receiver
```
[airclip] Starting as RECEIVER
[receiver] Server listening on port 5001
[receiver] Discovery on UDP port 37020
[receiver] Got text from 127.0.0.1
[receiver] ✓ Pasted text to clipboard
```

### Sender
```
[airclip] Starting as SENDER
[sender] Discovering receivers...
[sender] Found receiver at 127.0.0.1
[sender] Sent text to 127.0.0.1
```

## 🐛 Troubleshooting

### Camera won't open
```powershell
# Check if camera is available
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```
- Close other camera apps (Teams, Zoom, etc.)
- Restart terminal
- Try different camera: `VideoCapture(1)` or `VideoCapture(2)`

### "No receivers found" (Sender)
- Make sure Receiver is running
- Both devices must be on same network
- Try explicit target: `python main.py sender --target 127.0.0.1`
- Check firewall (ports 5001, 37020)

### Hand not detected
- Ensure good lighting
- Keep hand fully visible in camera frame
- Make deliberate, slow movements
- Check MediaPipe is installed: `pip install mediapipe`

### Port already in use
```powershell
# Find process using port 5001
netstat -ano | findstr :5001
# Kill it
taskkill /PID <PID> /F
```

### "Clipboard error"
- On Linux: `sudo apt-get install xclip xsel`
- On macOS: Should work out of box
- On Windows: Should work out of box
- Try copying text manually first

## 🧪 Testing Checklist

- [ ] Receiver starts without camera error
- [ ] Sender discovers receiver automatically
- [ ] Both windows show camera feed
- [ ] Hand landmarks visible (green dots)
- [ ] Copy gesture (fist) → `[sender] Sent text...`
- [ ] Receiver shows buffered content message
- [ ] Paste gesture (open hand) → `[receiver] ✓ Pasted...`
- [ ] Text appears in clipboard (test with Ctrl+V)
- [ ] Files saved in `received/` folder

## 💡 Tips

1. **Monitor Console:** Watch both terminals for debug messages
2. **Good Lighting:** Hand detection works best with bright, even lighting
3. **Clear Hand:** Keep hand fully in frame, not touching edges
4. **Fast Gestures:** Make quick, deliberate movements
5. **Test Clipboard:** Copy text manually before testing gestures

## 🔐 Security Notes

- No encryption (assumes trusted LAN)
- No authentication
- No rate limiting
- For production use, add:
  - TLS/SSL encryption
  - API key authentication
  - Rate limiting
  - Input validation

## 🚀 Future Enhancements

- [ ] File transfer support
- [ ] Custom gesture recording
- [ ] Multiple receiver support
- [ ] Encrypted transfers
- [ ] Mobile app
- [ ] Voice commands
- [ ] Gesture history
- [ ] Web UI dashboard

## 📦 Dependencies

- `opencv-python` - Camera & video processing
- `mediapipe` - Hand gesture detection
- `pyperclip` - Clipboard operations
- `numpy` - Numeric operations

**All consolidated in single `main.py` file - no additional modules needed!**

## ✨ What Was Consolidated

✅ All hand tracking code (was in `gestures/`)  
✅ All network code (was in `network/`)  
✅ All clipboard utilities (was in `utils/`)  
✅ Gesture classification logic  
✅ Image encoding/decoding  
✅ Server and client functionality  

**Result:** Single 550-line Python file with all features!

## 📞 Support

- GitHub Issues: [Report a bug](https://github.com/ShivamSrivastava0/AirClip/issues)
- Include OS, Python version, and error message
- Check console output for detailed logs

## 📄 License

MIT License - Free to use and modify

## 👤 Author

**Shivam Srivastava**
- GitHub: [@ShivamSrivastava0](https://github.com/ShivamSrivastava0)

---

**Happy gesturing! 🎉**
