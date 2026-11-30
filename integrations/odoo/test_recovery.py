import unittest
from ledger import Ledger
from recovery import recover

class TestRecovery(unittest.TestCase):
    def test_recovery(self):
        account="00000000-0000-4000-8000-000000000001"
        target="00000000-0000-4000-8000-000000000002"
        n={"external_key":"key","payload_hash":"hash","payload":{"amount":"10.00","nature":"income","date":"2026-01-01","currency":"BRL"}}
        r={"id":target,"account":{"id":account},"external_id":"key","source":"blue_odoo","date":"2026-01-01","currency":"BRL","amount_decimal":"-10.00"}
        ledger=Ledger(":memory:")
        self.addCleanup(ledger.close)
        ledger.claim("key","hash")
        for matches,state in [([],"missing"),([r,r],"ambiguous"),([r | {"amount_decimal":"-11"}],"conflict"),([r | {"source":"other"}],"conflict")]:
            self.assertEqual(recover(ledger,n,account,matches,approved=True)["state"],state)
            self.assertEqual(ledger.claim("key","hash"),"uncertain")
        self.assertFalse(recover(ledger,n,account,[r])["ledger_updated"])
        self.assertTrue(recover(ledger,n,account,[r],approved=True)["ledger_updated"])
        self.assertEqual(ledger.claim("key","hash"),"confirmed")
