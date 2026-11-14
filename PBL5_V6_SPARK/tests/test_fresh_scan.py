import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'pc'))
from controller import Controller
from test_controller import snapshot,result,CLIENT

class FreshScanTests(unittest.TestCase):
    def test_restored_store_on_start_is_not_selected_or_queried(self):
        c=Controller();c.opened('usb1',CLIENT,0)
        c.snapshot('usb1',snapshot(gen=10,phase='ready',sid='shop-a',ready=True),1)
        self.assertFalse(c.ready);self.assertIsNone(c.store);self.assertEqual(c.uid,'')
        self.assertIsNone(c.camera_stamp);self.assertEqual(c.jobs,[])
        self.assertEqual(c.commands[-1][1]['command'],'cancel')
        c.snapshot('usb1',snapshot(gen=9),1.5)
        c.snapshot('usb1',snapshot(gen=10,phase='backend_error'),2)
        self.assertEqual(c.jobs,[])
        c.retry();self.assertEqual(c.commands[-1][1]['command'],'cancel')
    def test_physical_rescan_same_uid_is_accepted(self):
        c=Controller();c.opened('usb1',CLIENT,0)
        c.snapshot('usb1',snapshot(gen=10),1)
        c.snapshot('usb1',snapshot(gen=11),2)
        self.assertFalse(c.awaiting_fresh_scan);self.assertIsNotNone(c.resolve_job)
        self.assertTrue(c.resolved(c.resolve_job,result(),3))
    def test_other_card_uses_its_uid_and_clears_old_store(self):
        c=Controller();c.opened('usb1',CLIENT,0)
        c.snapshot('usb1',snapshot(gen=10),1)
        c.snapshot('usb1',snapshot(gen=11),2);c.resolved(c.resolve_job,result(),3)
        c.snapshot('usb1',snapshot(gen=11,phase='ready',sid='shop-a',ready=True),4)
        self.assertTrue(c.ready)
        c.snapshot('usb1',snapshot(gen=12,uid='C79A0C03'),5)
        self.assertFalse(c.ready);self.assertIsNone(c.store)
        self.assertEqual(c.resolve_job.payload['uid'],'C79A0C03')
    def test_reopening_requires_another_physical_scan(self):
        c=Controller();c.opened('usb1',CLIENT,0)
        c.snapshot('usb1',snapshot(gen=10),1);c.snapshot('usb1',snapshot(gen=11),2)
        c.opened('usb2','b'*32,3)
        c.snapshot('usb2',snapshot(gen=12,client='b'*32),4)
        self.assertIsNone(c.resolve_job)
        c.snapshot('usb2',snapshot(gen=13,client='b'*32),5)
        self.assertIsNotNone(c.resolve_job)
if __name__=='__main__':unittest.main()
