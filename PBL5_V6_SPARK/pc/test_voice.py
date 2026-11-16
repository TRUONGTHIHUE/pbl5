"""Explicit audible smoke test. --engine edge sends this test text to Microsoft TTS."""
import argparse
import queue
import sys
import threading
import time
from speaker import Speaker

def main():
    p=argparse.ArgumentParser();p.add_argument('--engine',choices=('sapi','edge'),default='sapi');args=p.parse_args()
    if sys.platform!='win32':raise SystemExit('Test phat am thanh nay can Windows.')
    stop=threading.Event();events=queue.Queue()
    speaker=Speaker(stop,lambda:'voice-test',events,engine=args.engine)
    speaker.say('voice-test','Xin chào. Đã đọc được mã vạch. Vui lòng giữ yên sản phẩm.',priority=4)
    print('Dang thu giong Viet bang '+args.engine+'. Hay bat loa hoac tai nghe.')
    speaker.start()
    deadline=time.monotonic()+40
    try:
        while time.monotonic()<deadline:
            try:kind,text=events.get(timeout=.2)
            except queue.Empty:continue
            print(text)
            if kind=='audio_status':break
        else:print('Het thoi gian cho. Chua xac nhan am thanh.')
    finally:stop.set();speaker.join(timeout=3)
    print('Chi nguoi nghe moi xac nhan duoc am thanh thuc te. Khong co tieng thi chua demo ho tro nguoi mu.')
if __name__=='__main__':main()
