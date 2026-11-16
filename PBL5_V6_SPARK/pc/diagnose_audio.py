"""Read-only local audio/hand diagnostics; no Firebase or credentials are accessed.
Edge test sends only the fixed diagnostic sentence to Microsoft TTS.
MP3 retained locally for independent playback. No user camera frames are collected.
"""
import argparse
import asyncio
import hashlib
import importlib.metadata
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
TEXT='Xin chào. Đây là âm thanh kiểm tra. Chào mừng bạn đến cửa hàng.'

async def generate(path):
    import edge_tts
    await asyncio.wait_for(edge_tts.Communicate(TEXT,'vi-VN-HoaiMyNeural',
        proxy=os.getenv('HTTPS_PROXY') or os.getenv('https_proxy')).save(str(path)),timeout=25)

def inspect_hand():
    try:from setup_hand_model import NAME,SHA256
    except ImportError:
        print('HAND_MODULES_MISSING: chua co day du bo cap nhat tay/camera.');return
    path=ROOT/'models'/NAME
    if not path.is_file():
        print('HAND_MODEL_MISSING: chay pc/setup_hand_model.py');return
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA256:
        print('HAND_MODEL_BAD_HASH: chay pc/setup_hand_model.py');return
    try:
        import cv2,numpy as np
        from hand_detector import PalmDetector
        boxes=PalmDetector(path).infer(np.zeros((480,640,3),np.uint8))
        print('HAND_RUNTIME_OK OpenCV='+cv2.__version__+' black_image_palms='+str(len(boxes)))
    except Exception as e:print('HAND_RUNTIME_ERROR:',type(e).__name__)

def main():
    p=argparse.ArgumentParser();p.add_argument('--open-player',action='store_true');args=p.parse_args()
    print('PYTHON:',sys.version.split()[0]);print('PYTHON_EXE:',sys.executable)
    print('SPEECH_ENGINE_TEST: edge (fixed test text only)')
    inspect_hand()
    if sys.platform!='win32':print('WINDOWS_REQUIRED for audible playback');return
    try:
        import winsound
        winsound.Beep(900,200);time.sleep(.1);winsound.Beep(1200,200)
        print('BEEP_CALLED: ban co nghe hai tieng bip khong?')
    except Exception as e:print('BEEP_ERROR:',type(e).__name__)
    try:print('EDGE_TTS_VERSION:',importlib.metadata.version('edge-tts'))
    except importlib.metadata.PackageNotFoundError:
        print('EDGE_TTS_MISSING: cai pc/requirements-guide.txt');return
    out=ROOT/'work'/'audio_diagnostic'/'test_vi.mp3';out.parent.mkdir(parents=True,exist_ok=True)
    try:
        asyncio.run(generate(out))
        size=out.stat().st_size
        if size<1000:raise ValueError('audio_file_too_small')
        print('TTS_FILE_OK bytes='+str(size));print('MP3_PATH:',out)
    except Exception as e:
        code=type(e).__name__;status=getattr(e,'status',None)
        if isinstance(status,int):code+=' HTTP='+str(status)
        print('TTS_GENERATION_ERROR:',code)
        print('Chua tao duoc giong noi. Khong phai loi RFID hay Firestore.')
        return
    try:
        from windows_audio import play_mp3
        completed=play_mp3(out,timeout=20)
        print('MCI_PLAYBACK_COMPLETED:',completed)
        print('Phai xac nhan NGHE DUOC. Lenh thanh cong khong chung minh loa co tieng.')
    except Exception as e:
        print('PLAYBACK_ERROR:',type(e).__name__)
        if hasattr(e,'code'):print('MCI_ERROR_CODE:',e.code,'STAGE:',e.stage)
    if args.open_player:
        try:os.startfile(str(out));print('OPENED_DEFAULT_PLAYER: kiem tra am thanh trong ung dung vua mo.')
        except OSError:print('DEFAULT_PLAYER_ERROR: mo thu cong MP3_PATH o tren.')
    else:print('Neu MCI im lang, chay lai voi --open-player de thu trinh phat Windows.')
    print('Neu TTS_FILE_OK nhung khong nghe: kiem tra Windows Volume Mixer va thiet bi phat mac dinh.')
if __name__=='__main__':main()
