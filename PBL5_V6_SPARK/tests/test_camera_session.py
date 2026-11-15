import queue
import sys
import threading
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pc'))
from camera import CameraWorker

class CameraSessionTests(unittest.TestCase):
    def run_worker(self,changed_during_decode=False):
        state={'stamp':None};stop=threading.Event();frames=queue.Queue(maxsize=1);notices=queue.Queue()
        cap=Mock();cap.isOpened.return_value=True;cap.read.return_value=(True,'source')
        cv2=SimpleNamespace(VideoCapture=Mock(return_value=cap),cvtColor=Mock(return_value='rgb'),COLOR_BGR2RGB=1)
        yolo=Mock(return_value='model')
        modules={'cv2':cv2,'ultralytics':SimpleNamespace(YOLO=yolo),'pyzbar':SimpleNamespace(),'pyzbar.pyzbar':SimpleNamespace(decode=Mock())}
        def decode(*args):
            if changed_during_decode:state['stamp']=None;stop.set()
            return 'frame',{'00123'}
        with patch.dict(sys.modules,modules),patch('camera.decode_barcodes',side_effect=decode):
            worker=CameraWorker(Path(__file__),'0',frames,notices,stop,lambda:state['stamp'])
            worker.start()
            try:
                self.assertIn('Camera cho',notices.get(timeout=1)[1])
                cv2.VideoCapture.assert_not_called();yolo.assert_not_called()
                state['stamp']=('store-a',1)
                if changed_during_decode:
                    worker.join(timeout=2);self.assertFalse(worker.is_alive());self.assertTrue(frames.empty())
                else:
                    import time
                    deadline=time.monotonic()+2
                    packet=frames.get(timeout=2)
                    while not packet[2] and time.monotonic()<deadline: packet=frames.get(timeout=2)
                    self.assertEqual(packet[0],('store-a',1));self.assertEqual(packet[2],{'00123'})
                cv2.VideoCapture.assert_called_once();yolo.assert_called_once()
            finally:
                stop.set();worker.join(timeout=2)
            cap.release.assert_called_once()
    def test_camera_waits_for_ready_then_emits_scanned_code(self):self.run_worker()
    def test_store_change_during_inference_discards_frame(self):self.run_worker(True)
if __name__=='__main__':unittest.main()
