# utils/image_utils.py
import cv2
import base64
import numpy as np

def encode_image_to_base64_bgr(img_bgr, ext=".jpg", jpeg_quality=85):
    """Encode OpenCV BGR image to base64 string (JPEG)."""
    encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), jpeg_quality]
    success, buff = cv2.imencode(ext, img_bgr, encode_param)
    if not success:
        raise RuntimeError("Image encoding failed")
    b64 = base64.b64encode(buff.tobytes()).decode('utf-8')
    return b64

def decode_image_from_base64_bgr(b64str):
    """Decode base64 JPEG to OpenCV BGR image."""
    b = base64.b64decode(b64str.encode('utf-8'))
    arr = np.frombuffer(b, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    return img
