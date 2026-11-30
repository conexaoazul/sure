import unittest
from normalize import normalize

class TestNormalize(unittest.TestCase):
    def setUp(self):
        self.row = dict(id=1, company_id=2, journal_id=3, reconciled=True, transfer=False, amount="100.25", currency="BRL", date="2026-01-01")
    def run_row(self, **changes):
        return normalize(self.row | changes, instance="synthetic", company=2, journal=3)
    def test_replay(self):
        self.assertEqual(self.run_row(), self.run_row())
    def test_sign(self):
        self.assertEqual(self.run_row()["payload"]["nature"], "income")
        self.assertEqual(self.run_row(amount="-0.01")["payload"]["nature"], "expense")
    def test_changed_payload(self):
        a,b=self.run_row(),self.run_row(amount="100.26")
        self.assertEqual(a["external_key"],b["external_key"])
        self.assertNotEqual(a["payload_hash"],b["payload_hash"])
    def test_scope_and_quarantine(self):
        for change in [dict(company_id=9),dict(journal_id=9),dict(transfer=True),dict(transfer=None),dict(reconciled=False),dict(amount="0.001"),dict(amount="NaN"),dict(currency="USD")]:
            with self.assertRaises(ValueError):
                self.run_row(**change)

if __name__ == "__main__":
    unittest.main()
