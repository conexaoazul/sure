import unittest
from odoo_reader import OdooReader, candidate
from normalize import normalize

class TestReader(unittest.TestCase):
    def setUp(self):
        self.row={"id":5,"company_id":[2,"Synthetic"],"journal_id":[3,"Bank"],"date":"2026-01-01","amount":12.34,"currency_id":[1,"BRL"],"is_reconciled":True,"move_id":[6,"Synthetic"]}
    def test_read_contract(self):
        def transport(method,path,body,timeout):
            self.assertEqual(path,"/json/2/account.bank.statement.line/search_read")
            self.assertEqual(body["context"],{"allowed_company_ids":[2]})
            self.assertIn(["id",">",4],body["domain"])
            return [self.row]
        self.assertEqual(OdooReader(transport,2,3).page(4),[self.row])
    def test_wrong_scope(self):
        for row in [self.row | {"company_id":[9,"Other"]},self.row | {"id":4}]:
            with self.assertRaises(ValueError):
                OdooReader(lambda *a,**k:[row],2,3).page(4)
    def test_unknown_transfer_quarantine(self):
        c=candidate(self.row,currency_by_id={1:"BRL"},transfer_classification={})
        with self.assertRaises(ValueError):
            normalize(c,instance="synthetic",company=2,journal=3)
        c=candidate(self.row,currency_by_id={1:"BRL"},transfer_classification={5:False})
        self.assertEqual(normalize(c,instance="synthetic",company=2,journal=3)["payload"]["amount"],"12.34")
