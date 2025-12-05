# AirClip Quick Start Guide (Single Device Testing)

## 🚀 What You Need to Do

You have 1 laptop. To test AirClip on a **single device**, you'll run:
- **Terminal 1**: Receiver (listening for gestures)
- **Terminal 2**: Sender (making gestures)

---

## Step-by-Step Instructions

### 1️⃣ **Start the RECEIVER (Terminal 1)**

```powershell
cd "d:\AirClip Hand Gesture Project"
python sender_receiver.py receiver
```

**What happens:**
- A video window opens (webcam feed)
- You see: `[receiver] server + discovery + web UI started.`
- Server listens on port 5001
- Web UI available at http://localhost:5002 (optional - shows received payloads)

**Keep this terminal running!**

---

### 2️⃣ **Start the SENDER (Terminal 2)**

Open a NEW PowerShell window:

```powershell
cd "d:\AirClip Hand Gesture Project"
python sender_receiver.py sender
```

**What happens:**
- Another video window opens
- You see: `[sender] Using discovered receiver: 127.0.0.1`
- Sender automatically found the receiver
- Ready to send gestures

---

### 3️⃣ **Make Hand Gestures**

#### **Copy Gesture** (Sender window)
1. Show your hand to the camera in the **Sender window**
2. Make the **COPY gesture** (see gesture reference below)
3. Watch console for: `[sender] Sent text to 127.0.0.1`
4. Check **Receiver window** console: `[network] Received payload`

#### **Paste Gesture** (Receiver window)
1. In **Receiver window**, make the **PASTE gesture**
2. Content gets pasted to clipboard
3. Watch console for: `[receiver] Pasted text saved to...`

---

## 📋 Hand Gesture Reference

### Copy Gesture
- **How to:** Open your hand, fingers spread
- **Purpose:** Send clipboard text OR current camera frame
- **Expected:** Text from clipboard transfers, or camera image is captured

### Paste Gesture
- **How to:** Make a fist or specific closing gesture
- **Purpose:** Accept buffered incoming content
- **Expected:** Content moves from buffer to clipboard

*Exact gestures are defined in `gestures/gesture_utils.py` - adjust based on your preferences*

---

## 🌐 Optional: View Web UI

While receiver is running, open your browser:

```
http://localhost:5002
```

This shows:
- ✅ History of received payloads
- ✅ Text previews
- ✅ Image thumbnails
- ✅ Real-time updates via WebSocket

---

## ⚠️ Troubleshooting

### Problem: Camera window doesn't appear
**Solution:**
- Make sure no other app is using the camera
- Restart the terminal
- Check: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"`

### Problem: "No receivers discovered" (Sender)
**Solution:**
- Make sure Receiver is running (Terminal 1)
- Both must be on same network (localhost works)
- Try specific IP: `python sender_receiver.py sender --target 127.0.0.1`

### Problem: Gesture not detected
**Solution:**
- Ensure good lighting
- Keep hand fully in camera frame
- Move hand slowly and deliberately
- Check hand landmarks (green dots) appear

### Problem: Port 5001 already in use
**Solution:**
```powershell
# Find process using port 5001
netstat -ano | findstr :5001
# Kill it
taskkill /PID <PID> /F
```

### Problem: Web UI not loading (http://localhost:5002)
**Solution:**
- Make sure receiver is running
- Try different port: `python sender_receiver.py receiver --web-port 5003`
- Then visit: http://localhost:5003

---

## 📊 Testing Checklist

Before considering it working:

- [ ] Terminal 1 shows: `[receiver] server + discovery + web UI started`
- [ ] Receiver video window opens without crashes
- [ ] Terminal 2 shows: `[sender] Using discovered receiver: 127.0.0.1`
- [ ] Sender video window opens
- [ ] Hand landmarks visible (green dots on hand)
- [ ] Make copy gesture → see `[sender] Sent...` message
- [ ] Receiver shows: `[network] Received payload`
- [ ] Web UI loads at http://localhost:5002
- [ ] Make paste gesture on receiver → clipboard is updated

---

## 🎯 How It Works (Data Flow)

```
Sender (You make copy gesture)
    ↓
Capture clipboard text or camera frame
    ↓
Send via TCP to Receiver (port 5001)
    ↓
Receiver receives in queue
    ↓
Show in Web UI
    ↓
You make paste gesture on Receiver
    ↓
Content copied to clipboard
    ↓
Done! Paste anywhere with Ctrl+V
```

---

## 🔧 Key Ports

| Service | Port | Purpose |
|---------|------|---------|
| TCP Data | 5001 | Send/receive clipboard content |
| UDP Discovery | 37020 | Sender finds receiver |
| Web UI | 5002 | Browser interface |

---

## 💡 Pro Tips

1. **Monitor Both Windows:** Keep both terminals visible to see the flow
2. **Use Web UI:** Visit http://localhost:5002 to see what's being received
3. **Test Clipboard:** Copy some text first, then make copy gesture
4. **Debug Gestures:** Watch for gesture text in bottom-left corner
5. **Watch Logs:** Terminal messages tell you exactly what's happening

---

## Next: Testing Across Devices

Once this works on single device, test with another device:

```powershell
# On Device 2 (Sender)
python sender_receiver.py sender --target 192.168.1.100

# Replace 192.168.1.100 with Device 1's IP (get it from: ipconfig)
```

---

## Keyboard Controls

- **Q key** or **ESC** → Quit application
- Close video window → Also stops the app

---

## File Locations

- **Received text:** `received/text/*.txt`
- **Received images:** `received/images/*.jpg`
- **Logs:** Console output in terminal

---

## Still Having Issues?

1. Check `TESTING_GUIDE.md` for detailed troubleshooting
2. Review `README.md` for installation help
3. Check network files: `network/server.py`, `network/client.py`
4. Check gesture detection: `gestures/gesture_utils.py`

---

**Good luck! 🎉 Start with Step 1 now.**
