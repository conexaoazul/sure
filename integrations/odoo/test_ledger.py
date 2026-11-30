import tempfile
import unittest
from pathlib import Path
from ledger import Ledger

class TestLedger(unittest.TestCase):
    def test_restart_and_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.sqlite"
            a = Ledger(path)
            self.assertEqual(a.claim("key","hash"),"claimed")
            a.close()
            b = Ledger(path)
            self.assertEqual(b.claim("key","hash"),"uncertain")
            self.assertEqual(b.claim("key","changed"),"conflict")
            b.confirm("key","hash","synthetic-target")
            self.assertEqual(b.claim("key","hash"),"confirmed")
            b.close()

    def test_invalid_confirmation(self):
        a = Ledger(":memory:")
        a.claim("key","hash")
        with self.assertRaises(ValueError):
            a.confirm("key","wrong","target")
        with self.assertRaises(ValueError):
            a.confirm("key","hash","")
        self.assertEqual(a.claim("key","hash"),"uncertain")
        a.close()
