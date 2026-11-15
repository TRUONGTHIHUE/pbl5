"""Download the public OpenCV Zoo palm model, verify pinned SHA256, no Firebase access."""
from pathlib import Path
import hashlib
import urllib.request
import os
import tempfile
SOURCE_COMMIT='48b10fa505aeb51fbd127fc60a5c660040e823b7'
NAME='palm_detection_mediapipe_2023feb.onnx'
SHA256='78ff51c38496b7fc8b8ebdb6cc8c1abb02fa6c38427c6848254cdaba57fcce7c'
URL='https://media.githubusercontent.com/media/opencv/opencv_zoo/'+SOURCE_COMMIT+'/models/palm_detection_mediapipe/'+NAME

def main():
    target=Path(__file__).resolve().parents[1]/'models'/NAME
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest()==SHA256:
        print('HAND_MODEL_OK',target);return
    print('Tai model nhan dien long ban tay tu OpenCV Zoo (khoang 3.9 MB)...')
    with urllib.request.urlopen(URL,timeout=60) as response:data=response.read(5000001)
    if len(data)>5000000 or hashlib.sha256(data).hexdigest()!=SHA256:raise SystemExit('Sai checksum. Khong su dung file tai ve.')
    target.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.palm-',dir=target.parent)
    try:
        with os.fdopen(fd,'wb') as stream:stream.write(data)
        os.replace(name,target)
    finally:
        if os.path.exists(name):os.unlink(name)
    print('HAND_MODEL_OK',target)
if __name__=='__main__':main()
