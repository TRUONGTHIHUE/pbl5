"""Camera/YOLO/decoder run away from Tk and USB heartbeat threads."""
from __future__ import annotations
from pathlib import Path
import queue
import threading
import time
from protocol import valid_text


def decode_barcodes(source, model, decode, cv2, details=None) -> tuple[object, set[str]]:
    frame = source.copy()
    readings: set[str] = set()
    result = model.predict(source, imgsz=640, conf=.4, verbose=False)[0]
    h, w = source.shape[:2]
    crops = []
    boxes = []
    for box in result.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().tolist())
        left, top, right, bottom = max(0, x1-20), max(0, y1-20), min(w, x2+20), min(h, y2+20)
        if right <= left or bottom <= top: continue
        boxes.append((max(0,x1)/w,max(0,y1)/h,min(w,x2)/w,min(h,y2)/h))
        crops.append(source[top:bottom, left:right])
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 255), 2)
    def add_items(items):
        for item in items:
            kind=getattr(item,'type','')
            if kind in ('QRCODE','PDF417','DATAMATRIX'): continue
            try: value=item.data.decode('utf-8',errors='strict')
            except (UnicodeError,AttributeError): continue
            if kind in ('EAN13','EAN8','UPCA'):
                length={'EAN13':13,'EAN8':8,'UPCA':12}[kind]
                if len(value)!=length or not value.isascii() or not value.isdigit(): continue
                weighted=sum(int(c)*(3 if i%2==0 else 1) for i,c in enumerate(value[-2::-1]))
                if (weighted+int(value[-1]))%10: continue
            if valid_text(value,128): readings.add(value)
    def read_crop(crop):
        gray=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
        add_items(decode(gray))
        if not readings and hasattr(cv2,'rotate'):
            for rotation in (cv2.ROTATE_90_CLOCKWISE,cv2.ROTATE_180):
                add_items(decode(cv2.rotate(gray,rotation)))
    for crop in crops: read_crop(crop)
    if not readings: read_crop(source)
    if details is not None:
        details['boxes'] = tuple(boxes)
    return frame, readings


class CameraWorker(threading.Thread):
    def __init__(self, model_path: Path, camera_id: int, frames: queue.Queue, notices: queue.Queue,
                 stop: threading.Event, get_stamp, mirrored=True):
        super().__init__(daemon=True)
        self.model_path, self.camera_id = model_path, camera_id
        self.frames, self.notices, self.stop, self.get_stamp = frames, notices, stop, get_stamp
        self.mirrored = mirrored

    def run(self) -> None:
        cap = None
        model = None
        hands = None
        hand_checked = False
        from scan_guidance import ScanAssistant, Observation
        assistant = ScanAssistant()
        try:
            if not self.model_path.is_file():
                self.notices.put(('notice', 'Khong thay model barcode_best.pt. Can kiem tra --model de quet camera.'))
                return
            self.notices.put(('notice', 'Camera cho the RFID. Se tu mo sau khi dung cua hang va Wi-Fi co IP.'))
            failures = 0
            while not self.stop.is_set():
                stamp = self.get_stamp()
                if stamp is None:
                    assistant.reset()
                    if cap is not None:
                        cap.release(); cap = None
                        self.notices.put(('notice', 'Tam dung camera: cho chon lai cua hang va ket noi.'))
                    self.stop.wait(.1)
                    continue
                # Import/load inference runtime only after a usable RFID/store session.
                import cv2
                from ultralytics import YOLO
                from pyzbar.pyzbar import decode
                if model is None:
                    self.notices.put(('notice', 'Dang tai model YOLO barcode...'))
                    model = YOLO(str(self.model_path))
                if self.get_stamp() != stamp:
                    continue
                if not hand_checked:
                    hand_checked = True
                    try:
                        from hand_detector import PalmDetector, MODEL_NAME
                        palm_path = Path(__file__).resolve().parents[1]/'models'/MODEL_NAME
                        hands = PalmDetector(palm_path)
                    except Exception:
                        hands = None
                        self.notices.put(('notice', 'Nhan dien tay chua san sang. Chay pc/setup_hand_model.py; chua du dieu kien demo huong dan tay.'))
                if cap is None:
                    cap = cv2.VideoCapture(self.camera_id)
                    if not cap.isOpened():
                        self.notices.put(('notice', 'Khong mo duoc camera. Dong chuong trinh va thu --camera 1.'))
                        return
                    failures = 0
                    self.notices.put(('notice', 'Camera YOLO + pyzbar da mo. Dua ma vach vao camera de tu dong tra san pham.'))
                ok, source = cap.read()
                if not ok:
                    failures += 1
                    if failures >= 10: raise OSError('camera_read_failed')
                    self.stop.wait(.1); continue
                failures = 0
                details = {}
                frame, raw_readings = decode_barcodes(source, model, decode, cv2, details)
                palms = ()
                if hands is not None:
                    try: palms = tuple(hands.infer(source))
                    except Exception:
                        hands = None
                        self.notices.put(('notice', 'Bo nhan dien tay gap loi. Khong the ket luan co/khong co tay.'))
                brightness = sharpness = None
                try:
                    gray = cv2.cvtColor(source, cv2.COLOR_BGR2GRAY)
                    brightness = float(gray.mean())
                    sharpness = float(cv2.Laplacian(gray,cv2.CV_64F).var())
                except (AttributeError, TypeError): pass
                readings, hint = assistant.update(Observation(hands=palms,
                    barcode_boxes=details.get('boxes',()),readings=frozenset(raw_readings),
                    hand_available=hands is not None,brightness=brightness,sharpness=sharpness,
                    mirrored=self.mirrored),time.monotonic(),stamp)
                if hint:
                    self.notices.put(('scan_hint',stamp,hint.code,hint.text,time.monotonic()))
                if hasattr(source,'shape'):
                    h,w=source.shape[:2]
                    cv2.rectangle(frame,(int(w*.35),int(h*.30)),(int(w*.65),int(h*.70)),(0,220,0),2)
                    for x1,y1,x2,y2 in palms:
                        cv2.rectangle(frame,(int(x1*w),int(y1*h)),(int(x2*w),int(y2*h)),(255,100,0),2)
                    if self.mirrored: frame = cv2.flip(frame,1)
                if self.get_stamp() != stamp:
                    continue  # Card changed or Wi-Fi lost while inference was running.
                packet = (stamp, cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), readings, time.monotonic())
                try: self.frames.put_nowait(packet)
                except queue.Full:
                    try: self.frames.get_nowait()
                    except queue.Empty: pass
                    try: self.frames.put_nowait(packet)
                    except queue.Full: pass
        except ImportError:
            self.notices.put(('notice', 'Thieu thu vien camera/YOLO/pyzbar hoac ZBar DLL. Xem huong dan Windows.'))
        except Exception:
            self.notices.put(('notice', 'Camera/model/decoder gap loi. Can kiem tra dependency/model va khoi dong lai de quet.'))
        finally:
            if cap is not None: cap.release()
