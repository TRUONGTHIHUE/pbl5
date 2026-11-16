"""Windows MCI MP3 playback. Errors expose numeric/system codes, never speech text."""
import ctypes
import time

class PlaybackError(OSError):
    def __init__(self,stage,code,message=''):
        self.stage,self.code=stage,int(code)
        super().__init__('MCI_'+stage+' code='+str(code)+(' '+message if message else ''))

def play_mp3(path,cancel=lambda:False,timeout=30,send=None,error_text=None):
    if send is None:
        send=ctypes.windll.winmm.mciSendStringW
        send.argtypes=[ctypes.c_wchar_p,ctypes.c_wchar_p,ctypes.c_uint,ctypes.c_void_p]
        send.restype=ctypes.c_uint
        def error_text(code):
            buf=ctypes.create_unicode_buffer(256)
            ctypes.windll.winmm.mciGetErrorStringW(code,buf,256)
            return buf.value
    def mci(stage,command):
        buf=ctypes.create_unicode_buffer(256)
        code=send(command,buf,256,0)
        if code:raise PlaybackError(stage,code,error_text(code) if error_text else '')
        return buf.value
    alias='pbl5speech';opened=False
    try:
        mci('open','open "'+str(path)+'" type mpegvideo alias '+alias);opened=True
        mci('play','play '+alias);started=time.monotonic()
        while mci('status','status '+alias+' mode')=='playing':
            if cancel() or time.monotonic()-started>timeout:return False
            time.sleep(.05)
        return not cancel()
    finally:
        if opened:send('close '+alias,None,0,0)
