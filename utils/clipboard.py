# utils/clipboard.py
import pyperclip
import platform
import os
from PIL import Image
import io
import sys

def copy_text(text):
    try:
        pyperclip.copy(text)
        return True
    except Exception as e:
        print("copy_text failed:", e)
        return False

def get_clipboard_text():
    try:
        return pyperclip.paste()
    except Exception as e:
        print("get_clipboard_text failed:", e)
        return ""

def save_image_and_open_temp(img_bgr, filename="received/images/pasted_img.jpg"):
    import cv2
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    cv2.imwrite(filename, img_bgr)
    try:
        if platform.system() == "Darwin":
            os.system(f"open '{filename}'")
        elif platform.system() == "Windows":
            os.startfile(filename)
        else:
            os.system(f"xdg-open '{filename}' &>/dev/null")
    except Exception as e:
        print("open image failed:", e)
    return filename

# Best-effort: platform-specific image clipboard sets
def image_to_clipboard(img_bgr):
    """
    Try to set OS image clipboard:
      - Windows: using pywin32 (win32clipboard)
      - macOS: using PyObjC AppKit
    If libraries missing or fail, returns False and caller can use fallback (save and open).
    """
    import cv2
    try:
        if platform.system() == "Windows":
            # try pywin32 approach
            try:
                import win32clipboard, win32con
                from PIL import Image
                import io
            except Exception as e:
                print("pywin32 not available:", e)
                return False
            # Convert BGR to RGB
            img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(img_rgb)
            output = io.BytesIO()
            im.save(output, format='BMP')
            data = output.getvalue()[14:]  # BMP header must be removed for Win32 API
            output.close()
            try:
                win32clipboard.OpenClipboard()
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32con.CF_DIB, data)
                win32clipboard.CloseClipboard()
                return True
            except Exception as e:
                print("Win clipboard write failed:", e)
                try:
                    win32clipboard.CloseClipboard()
                except:
                    pass
                return False

        elif platform.system() == "Darwin":
            # try PyObjC AppKit
            try:
                from AppKit import NSPasteboard, NSPasteboardTypePNG, NSImage
                from Foundation import NSData
            except Exception as e:
                print("PyObjC not available:", e)
                return False
            # convert BGR to PNG bytes via PIL
            img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(img_rgb)
            buf = io.BytesIO()
            im.save(buf, format='PNG')
            data = buf.getvalue()
            buf.close()
            nsdata = NSData.dataWithBytes_length_(data, len(data))
            pb = NSPasteboard.generalPasteboard()
            pb.clearContents()
            pb.writeObjects_([nsdata])
            return True
        else:
            # Linux/other: try xclip/xdg utilities are distro dependent
            return False
    except Exception as e:
        print("image_to_clipboard failed:", e)
        return False
