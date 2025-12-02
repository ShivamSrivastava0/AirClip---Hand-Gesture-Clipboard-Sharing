# gestures/gesture_utils.py
import math

def _dist(a, b):
    return math.hypot(a.x - b.x, a.y - b.y)

def is_pinching(landmarks, threshold=0.05):
    """
    Thumb tip (4) and index tip (8) close -> pinch
    Landmarks are normalized [0..1], threshold ~0.04..0.06 depending on camera.
    """
    if not landmarks:
        return False
    return _dist(landmarks[4], landmarks[8]) < threshold

def fingers_extended_count(landmarks):
    """
    Heuristic: fingertip y < pip y (normalized coords) indicates finger extended (for upright hand).
    Works for most camera orientations; may need tuning.
    """
    if not landmarks:
        return 0
    tips = [8, 12, 16, 20]
    pips = [6, 10, 14, 18]
    count = 0
    for t, p in zip(tips, pips):
        if landmarks[t].y < landmarks[p].y:
            count += 1
    return count

def classify_gesture(landmarks):
    """
    Returns: 'copy' for pinch/fist, 'paste' for open palm, or None.
    Logic:
     - Pinch detected -> COPY
     - 3-4 fingers extended -> PASTE
     - Otherwise None
    """
    if not landmarks:
        return None
    if is_pinching(landmarks, threshold=0.05):
        return "copy"
    fe = fingers_extended_count(landmarks)
    if fe >= 3:
        return "paste"
    return None
