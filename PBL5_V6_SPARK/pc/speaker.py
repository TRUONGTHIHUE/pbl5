"""Windows speech with priority, expiring guidance, session cancellation.
SAPI is offline and default. --speech-engine edge explicitly opts into online Microsoft TTS.
Only utterance text is sent by Edge; never credentials or camera frames.
"""
import asyncio
import heapq
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading
import time

SCRIPT = r'''
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$vi = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -like 'vi-*' } | Select-Object -First 1
if (-not $vi) { exit 42 }
$s.SelectVoice($vi.VoiceInfo.Name)
$payload = [Console]::In.ReadLine() | ConvertFrom-Json
$s.Speak($payload.text)
$s.Dispose()
'''

class Speaker(threading.Thread):
    def __init__(self,stop,get_identity,notices,engine='sapi'):
        super().__init__(daemon=True)
        self.stop,self.get_identity,self.notices=stop,get_identity,notices
        self.engine=engine
        self.enabled=sys.platform=='win32'
        self.jobs=queue.PriorityQueue(maxsize=8)
        self.serial=0;self.guide_serial=0;self.urgent_serial=0

    def say(self,identity,text,priority=3):
        if not self.enabled:return
        self.serial+=1
        if priority==0:self.guide_serial=self.serial
        else:self.urgent_serial=self.serial
        item=(-priority,self.serial,identity,str(text)[:1000],time.monotonic()+(8 if priority==0 else 30))
        with self.jobs.mutex:
            if priority>0:
                self.jobs.queue[:]=[x for x in self.jobs.queue if -x[0]>0]
                heapq.heapify(self.jobs.queue)
            if len(self.jobs.queue)>=self.jobs.maxsize:return
            heapq.heappush(self.jobs.queue,item)
            self.jobs.not_empty.notify()

    def _valid(self,item):
        neg,number,identity,_,expiry=item
        return (not self.stop.is_set() and identity==self.get_identity() and time.monotonic()<expiry
                and (-neg!=0 or (number==self.guide_serial and number>self.urgent_serial)))

    def _interrupted(self,item):
        if not self._valid(item):return True
        with self.jobs.mutex:
            return bool(self.jobs.queue and self.jobs.queue[0][0]<item[0])

    def _sapi(self,item):
        process=None
        try:
            process=subprocess.Popen(['powershell.exe','-NoProfile','-NonInteractive','-Command',SCRIPT],
                stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            process.stdin.write((json.dumps({'text':item[3]},ensure_ascii=True)+'\n').encode('ascii'));process.stdin.close()
            started=time.monotonic()
            while process.poll() is None:
                if self.stop.wait(.1) or self._interrupted(item) or time.monotonic()-started>30:
                    process.terminate();break
            process.wait(timeout=3)
            if process.returncode==42:
                self.enabled=False
                self.notices.put(('audio_status','Chua co giong vi-VN cua SAPI. Cai giong tuong thich hoac dung --speech-engine edge (TTS online).'))
            return process.returncode==0
        finally:
            if process is not None and process.poll() is None:process.kill();process.wait()

    def _edge(self,item):
        import ctypes
        import edge_tts
        async def generate(path):
            await asyncio.wait_for(edge_tts.Communicate(item[3],'vi-VN-HoaiMyNeural',proxy=os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')).save(str(path)),timeout=20)
        with tempfile.TemporaryDirectory(prefix='pbl5-speech-') as tmp:
            path=Path(tmp)/'speech.mp3'
            asyncio.run(generate(path))
            if self._interrupted(item):return False
            send=ctypes.windll.winmm.mciSendStringW
            send.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p]
            send.restype=ctypes.c_uint
            def mci(command):
                buffer=ctypes.create_unicode_buffer(256)
                code=send(command,buffer,256,0)
                if code:raise OSError('windows_mp3_playback_failed')
                return buffer.value
            opened=False
            try:
                mci('open "'+str(path)+'" type mpegvideo alias pbl5speech');opened=True
                mci('play pbl5speech');started=time.monotonic()
                completed=True
                while mci('status pbl5speech mode')=='playing':
                    if self.stop.wait(.1) or self._interrupted(item) or time.monotonic()-started>30:
                        completed=False;break
                return completed
            finally:
                if opened:send('close pbl5speech',None,0,0)

    def run(self):
        if not self.enabled:return
        while not self.stop.is_set():
            try:item=self.jobs.get(timeout=.2)
            except queue.Empty:continue
            if not self._valid(item):continue
            try:
                if self.engine=='edge':completed=self._edge(item)
                else:completed=self._sapi(item)
                if not completed and self.enabled and self._valid(item) and not self._interrupted(item):
                    raise OSError('speech_not_completed')
                if completed and self.enabled and self._valid(item):
                    self.notices.put(('audio_status','Da gui am thanh qua '+self.engine+'. Can nguoi ho tro kiem tra nghe ro bang loa/tai nghe.'))
            except Exception:
                # No arbitrary service responses/credentials in GUI or logs.
                self.notices.put(('audio_status','Khong phat duoc giong noi. Kiem tra loa/voice; voi Edge can Internet va requirements-guide.txt.'))
