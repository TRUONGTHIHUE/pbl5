import queue
import sys
import threading
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pc'))
from scan_guidance import Observation as O,ScanAssistant,choose_hint,direction
from speaker import Speaker
from app import product_description

class GuidanceTests(unittest.TestCase):
    def test_no_hand_not_claimed_when_detector_unavailable(self):
        self.assertEqual(choose_hint(O(hand_available=False)).code,'hand_unavailable')
        self.assertEqual(choose_hint(O()).code,'no_hand')
    def test_hand_never_proves_barcode_or_product(self):
        hint=choose_hint(O(hands=((.4,.4,.6,.6),)))
        self.assertEqual(hint.code,'hand_center');self.assertIn('chưa thấy mã',hint.text)
    def test_mirrored_directions(self):
        box=(.0,.4,.2,.6)
        self.assertEqual(direction(box,True).code,'move_left')
        self.assertEqual(direction(box,False).code,'move_right')
        self.assertEqual(direction((.4,.0,.6,.2),True).code,'move_down')
        self.assertEqual(direction((.4,.8,.6,1),True).code,'move_up')
    def test_dark_and_multiple_hands(self):
        self.assertEqual(choose_hint(O(brightness=20)).code,'dark')
        self.assertEqual(choose_hint(O(hands=((0,0,.1,.1),(.6,.6,.8,.8)))).code,'multiple_hands')
    def test_barcode_region_is_not_decode_success(self):
        hint=choose_hint(O(barcode_boxes=((.3,.4,.7,.6),)))
        self.assertEqual(hint.code,'barcode_region');self.assertIn('chưa đọc được',hint.text)
    def test_size_blur_and_barcode_priority_over_hand(self):
        self.assertEqual(choose_hint(O(barcode_boxes=((.45,.45,.55,.55),))).code,'small_barcode')
        self.assertEqual(choose_hint(O(barcode_boxes=((.3,.4,.7,.6),),sharpness=10)).code,'blur')
        self.assertEqual(choose_hint(O(hands=((.0,.4,.1,.6),),barcode_boxes=((.3,.4,.7,.6),))).code,'barcode_region')
    def test_stable_decode_needs_time_and_three_observations(self):
        a=ScanAssistant();o=O(readings=frozenset({'00123'}))
        for t in (0,.05):self.assertEqual(a.update(o,t,'session')[0],set())
        self.assertEqual(a.update(o,.10,'session')[0],set())
        codes,hint=a.update(o,.25,'session')
        self.assertEqual(codes,{'00123'});self.assertEqual(hint.code,'decoded')
        self.assertIsNone(a.update(o,.4,'session')[1])
    def test_multiple_codes_never_choose_arbitrary_first(self):
        a=ScanAssistant();o=O(readings=frozenset({'00123','99999'}))
        for t in (0,.7,1.4):self.assertEqual(a.update(o,t,'s')[0],set())
    def test_no_hand_does_not_block_valid_decoded_barcode(self):
        a=ScanAssistant();o=O(readings=frozenset({'00123'}),hand_available=False)
        a.update(o,0,'s');a.update(o,.1,'s')
        self.assertEqual(a.update(o,.3,'s')[0],{'00123'})
    def test_session_change_and_interrupted_consensus(self):
        a=ScanAssistant();o=O(readings=frozenset({'00123'}))
        a.update(o,0,'a');a.update(o,.1,'a')
        self.assertEqual(a.update(o,.3,'b')[0],set())
        a.update(O(),.4,'b');self.assertEqual(a.update(o,.5,'b')[0],set())
        self.assertEqual(a.update(o,.6,None),(set(),None))
    def test_hints_debounce_and_do_not_speak_each_frame(self):
        a=ScanAssistant();o=O()
        self.assertIsNone(a.update(o,0,'s')[1])
        self.assertEqual(a.update(o,.7,'s')[1].code,'no_hand')
        for t in (1,2,3,4,5):self.assertIsNone(a.update(o,t,'s')[1])
    def test_product_description_does_not_read_internal_fields(self):
        text=product_description({'name':'Kẹo','price':'20,000','shelfLife':'12 tháng','createdAt':'PRIVATE_METADATA','rowIndex':2})
        self.assertIn('20000 đồng',text);self.assertNotIn('PRIVATE_METADATA',text)

class SpeechQueueTests(unittest.TestCase):
    def speaker(self):
        s=Speaker(threading.Event(),lambda:'s',queue.Queue());s.enabled=True;return s
    def test_new_guidance_invalidates_old_direction(self):
        s=self.speaker();s.say('s','left',0);old=s.jobs.get_nowait();s.say('s','right',0)
        self.assertFalse(s._valid(old));self.assertTrue(s._valid(s.jobs.get_nowait()))
    def test_product_drops_queued_guidance_and_preempts_active_guidance(self):
        s=self.speaker();s.say('s','left',0);old=s.jobs.get_nowait();s.say('s','right',0)
        s.say('s','product',4)
        self.assertEqual(s.jobs.qsize(),1);self.assertTrue(s._interrupted(old))
        self.assertEqual(s.jobs.get_nowait()[3],'product')
    def test_store_change_discards_old_utterance(self):
        s=self.speaker();s.say('old-store','wrong result',4)
        self.assertFalse(s._valid(s.jobs.get_nowait()))


class BarcodeValidationTests(unittest.TestCase):
    def test_ean_checksum_and_qr_are_not_accepted_as_product_barcode(self):
        from camera import decode_barcodes
        import numpy as np
        from types import SimpleNamespace
        class CV:
            COLOR_BGR2GRAY=1
            def cvtColor(self,image,_):return image[:,:,0]
            def rectangle(self,*args):pass
        class Model:
            def predict(self,*args,**kwargs):return [SimpleNamespace(boxes=[])]
        def decode(image):return [SimpleNamespace(data=b'8936114080022',type='EAN13'),
            SimpleNamespace(data=b'8936114080023',type='EAN13'),SimpleNamespace(data=b'https://example.invalid',type='QRCODE')]
        _,codes=decode_barcodes(np.zeros((60,100,3),np.uint8),Model(),decode,CV())
        self.assertEqual(codes,{'8936114080022'})

if __name__=='__main__':unittest.main()
