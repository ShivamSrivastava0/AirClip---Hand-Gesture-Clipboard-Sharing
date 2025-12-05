# Single Device Testing Guide for AirClip

## Overview
Since you have only one laptop, you'll test AirClip by:
1. Running the **receiver** in one terminal (background process)
2. Running the **sender** in another terminal
3. Using hand gestures detected by your webcam to send/receive content

---

## Setup Instructions

### Step 1: Open Two Terminals
1. Open **Terminal 1** → This will run the Receiver
2. Open **Terminal 2** → This will run the Sender

### Step 2: Start the Receiver (Terminal 1)
```powershell
cd "d:\AirClip Hand Gesture Project"
python sender_receiver.py receiver
```

**Expected Output:**
```
[airclip] Starting as: receiver
[receiver] server + discovery + web UI started.
```

This will:
- ✅ Start TCP server on port 5001
- ✅ Start UDP discovery responder on port 37020
- ✅ Launch web UI on http://localhost:5002
- ✅ Display video feed with hand tracking

### Step 3: Open Web UI (Browser)
While receiver is running, open your browser and go to:
```
http://localhost:5002
```

You should see the receiver's web interface showing incoming payloads.

### Step 4: Start the Sender (Terminal 2)
```powershell
cd "d:\AirClip Hand Gesture Project"
python sender_receiver.py sender
```

**Expected Output:**
```
[airclip] Starting as: sender
[sender] Searching for receivers on LAN...
[sender] Using discovered receiver: 127.0.0.1
```

This will:
- ✅ Auto-discover your receiver (localhost)
- ✅ Display video feed with hand tracking
- ✅ Ready for gesture commands

---

## Testing Gestures

### Copy Gesture
1. **In Sender Terminal/Window:**
   - Make the **Copy Gesture** with your hand
   - The script will grab text from your clipboard or camera frame
   - Look for message: `[network] Sending payload...`

2. **Expected Result:**
   - Text/image transfers to receiver
   - Web UI (http://localhost:5002) shows the payload
   - Receiver displays: `[network] Received payload`

### Paste Gesture
1. **In Receiver Terminal/Window:**
   - Make the **Paste Gesture** with your hand
   - The buffered payload gets pasted to clipboard
   - Look for message: `[clipboard] Text pasted successfully`

2. **Expected Result:**
   - Content appears in your clipboard
   - You can paste it anywhere (Ctrl+V)

---

## Gesture Reference

### Copy Gesture
- **Hand Shape:** Open hand, fingers spread
- **Motion:** Quick swipe motion (varies by implementation)
- **Purpose:** Send clipboard content or camera frame

### Paste Gesture
- **Hand Shape:** Closed fist or specific gesture
- **Motion:** Quick swipe in opposite direction
- **Purpose:** Accept buffered incoming content

*Check `gestures/gesture_utils.py` for exact gesture definitions*

---

## Troubleshooting Single-Device Testing

### Issue: "No receivers discovered"
**Solution:**
- Receiver is not running in Terminal 1
- Make sure step 2 is completed
- Verify port 37020 is not blocked

### Issue: Camera won't open
**Solution:**
- Close any other camera apps (Teams, Zoom, etc.)
- Try: `python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"`
- If False, restart terminal and try again

### Issue: Clipboard operations fail
**Solution:**
- Windows: Should work out of the box
- Try copying text manually first: `pyperclip.copy('test')`

### Issue: Web UI not loading
**Solution:**
- Make sure receiver is running
- Check if port 5002 is in use: `netstat -ano | findstr :5002`
- Try different port: `python sender_receiver.py receiver --web-port 5003`

### Issue: Hand detection not working
**Solution:**
- Ensure good lighting
- Keep hand within camera frame
- MediaPipe needs clear hand visibility
- Check gestures/hand_tracking.py for confidence thresholds

---

## Testing Checklist

- [ ] Receiver starts without errors
- [ ] Web UI loads at http://localhost:5002
- [ ] Sender discovers receiver automatically
- [ ] Camera feed shows in both windows
- [ ] Hand is detected (green landmarks visible)
- [ ] Copy gesture triggers payload send
- [ ] Receiver shows "Payload received"
- [ ] Paste gesture copies to clipboard
- [ ] Clipboard content is correct

---

## What's Happening Behind the Scenes

1. **Receiver Mode:**
   - Listens on TCP port 5001
   - Broadcasts availability via UDP on port 37020
   - Stores received payloads in queue
   - Web UI updates in real-time

2. **Sender Mode:**
   - Broadcasts discovery request on UDP port 37020
   - Receives receiver IP from response
   - Connects via TCP to port 5001
   - Sends payload when gesture detected

3. **Data Flow:**
   ```
   Sender (Copy Gesture)
      ↓
   Clipboard/Camera Content
      ↓
   TCP Connection to Receiver (port 5001)
      ↓
   Receiver (queue.put(payload))
      ↓
   Web UI Shows Content
      ↓
   Receiver (Paste Gesture)
      ↓
   Clipboard.copy(content)
   ```

---

## Next Steps

### After Testing Works:
1. Test with actual device on network
2. Modify network.py for external IPs (if needed)
3. Add more gesture types
4. Implement file transfer
5. Add encryption for security

### Port Forwarding (for testing across networks):
- Forward port 5001 to receiver device
- Forward port 37020 for discovery (UDP)
- Update sender with external IP

---

## Network Ports Used

| Port | Protocol | Purpose | Direction |
|------|----------|---------|-----------|
| 5001 | TCP | Data transfer | Sender → Receiver |
| 37020 | UDP | Device discovery | Sender → Receiver |
| 5002 | TCP | Web UI | Browser → Receiver |

---

## Tips for Success

✅ **Good Lighting:** Hand detection works better with good lighting  
✅ **Clear Hand:** Keep hand fully visible in camera frame  
✅ **Fast Gestures:** Make gesture movements quick and deliberate  
✅ **Monitor Console:** Watch both terminals for debug messages  
✅ **Web UI:** Check web UI for payload history  
✅ **Clipboard:** Manually test clipboard before testing gestures  

---

## Debug Mode

To see more detailed logs, modify sender_receiver.py:

```python
# Add this at the top
import logging
logging.basicConfig(level=logging.DEBUG)
```

Then run with: `python sender_receiver.py receiver 2>&1`

This will show all network and clipboard operations.

---

Enjoy testing AirClip! 🎉
