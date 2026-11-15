import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pc'))
from app import StoreWelcome

class StoreWelcomeTests(unittest.TestCase):
    def setUp(self):
        self.w=StoreWelcome();self.a={'id':'a','name':'STORE01'};self.b={'id':'b','name':'STORE02'}
    def test_no_greeting_before_authorization_and_ready(self):
        self.assertIsNone(self.w.message(('scan',1),None,False))
        self.assertIsNone(self.w.message(('scan',1),self.a,False))
        self.assertIsNone(self.w.message(('scan',1),None,True))
    def test_greeting_uses_firebase_name(self):
        text=self.w.message(('scan',1),self.a,True)
        self.assertIn('Bạn đã đến cửa hàng STORE01',text)
        self.assertIn('Chào mừng bạn đến cửa hàng STORE01',text)
    def test_no_repetition_for_heartbeat_or_wifi_reconnect(self):
        self.w.message(('scan',1),self.a,True)
        for _ in range(10):self.assertIsNone(self.w.message(('scan',1),self.a,True))
        self.assertIsNone(self.w.message(('scan',1),self.a,False))
        self.assertIsNone(self.w.message(('scan',1),self.a,True))
    def test_another_store_gets_its_own_greeting(self):
        self.w.message(('scan',1),self.a,True)
        self.assertIn('STORE02',self.w.message(('scan',2),self.b,True))
    def test_physical_rescan_same_store_gets_new_greeting(self):
        self.w.message(('scan',1),self.a,True)
        self.assertIn('STORE01',self.w.message(('scan',2),self.a,True))
if __name__=='__main__':unittest.main()
