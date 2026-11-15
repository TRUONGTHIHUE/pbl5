import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pc'))
from windows_audio import play_mp3,PlaybackError

class PlaybackTests(unittest.TestCase):
    def test_completion_and_close(self):
        calls=[]
        def send(command,buffer,*_):
            calls.append(command)
            if command.startswith('status'):buffer.value='stopped'
            return 0
        self.assertTrue(play_mp3('fake-test.mp3',send=send));self.assertEqual(calls[-1],'close pbl5speech')
    def test_mci_numeric_error_retained(self):
        with self.assertRaises(PlaybackError) as context:play_mp3('fake-test.mp3',send=lambda *_:277)
        self.assertEqual(context.exception.code,277);self.assertEqual(context.exception.stage,'open')
    def test_session_cancellation_closes_device(self):
        calls=[]
        def send(command,buffer,*_):
            calls.append(command)
            if command.startswith('status'):buffer.value='playing'
            return 0
        self.assertFalse(play_mp3('fake-test.mp3',send=send,cancel=lambda:True))
        self.assertEqual(calls[-1],'close pbl5speech')
if __name__=='__main__':unittest.main()
