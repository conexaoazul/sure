import unittest
from dry_run import preview
from normalize import normalize

class TestPreview(unittest.TestCase):
    def test_preview(self):
        scope=dict(instance="synthetic",company=2,journal=3)
        a=dict(id=1,company_id=2,journal_id=3,reconciled=True,transfer=False,amount="10.25",currency="BRL",date="2026-01-01")
        b=a | {"id":2,"amount":"-3.00"}
        c=a | {"id":3}
        n=normalize(c,**scope)
        existing={n["external_key"]:{"hash":n["payload_hash"],"state":"confirmed"}}
        result=preview([a,a,b,c,a | {"id":4,"transfer":None}],existing=existing,**scope)
        self.assertEqual(result["counts"],{"eligible":2,"duplicate_input":1,"confirmed":1,"quarantine":1})
        self.assertEqual(result["eligible_totals"],{"income":"10.25","expense":"3.00"})
        self.assertFalse(result["safe_to_apply"])
    def test_conflict(self):
        scope=dict(instance="synthetic",company=2,journal=3)
        a=dict(id=1,company_id=2,journal_id=3,reconciled=True,transfer=False,amount="10.25",currency="BRL",date="2026-01-01")
        result=preview([a,a | {"amount":"11.00"}],existing={},**scope)
        self.assertEqual(result["counts"]["conflict_input"],1)
        self.assertFalse(result["safe_to_apply"])
