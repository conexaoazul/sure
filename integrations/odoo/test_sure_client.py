import unittest
from ledger import Ledger
from sure_client import SureClient, submit

ACCOUNT = "00000000-0000-4000-8000-000000000001"
TARGET = "00000000-0000-4000-8000-000000000002"

class TestSure(unittest.TestCase):
    def setUp(self):
        self.n = {"external_key":"key","payload_hash":"hash","payload":{"date":"2026-01-01","amount":"10.25","currency":"BRL","nature":"income"}}
        self.ledger = Ledger(":memory:")
        self.addCleanup(self.ledger.close)
        self.calls = []
    def response(self, status=201, amount="-10.25"):
        def transport(method,path,body,timeout):
            self.calls.append(body)
            return status, {"id":TARGET,"account":{"id":ACCOUNT},"date":"2026-01-01","currency":"BRL","amount_decimal":amount}
        return SureClient(transport,ACCOUNT)
    def test_create_replay(self):
        c=self.response()
        self.assertEqual(submit(c,self.ledger,self.n),"confirmed")
        self.assertEqual(submit(c,self.ledger,self.n),"confirmed")
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.calls[0]["transaction"]["external_id"],"key")
    def test_existing_mismatch(self):
        with self.assertRaises(ValueError):
            submit(self.response(200,"-11"),self.ledger,self.n)
        self.assertEqual(submit(self.response(),self.ledger,self.n),"uncertain")
        self.assertEqual(len(self.calls),1)
    def test_timeout(self):
        def fail(*args,**kwargs):
            raise TimeoutError()
        with self.assertRaises(TimeoutError):
            submit(SureClient(fail,ACCOUNT),self.ledger,self.n)
        self.assertEqual(submit(self.response(),self.ledger,self.n),"uncertain")
        self.assertEqual(self.calls,[])
    def test_http_failure(self):
        with self.assertRaises(RuntimeError):
            submit(self.response(422),self.ledger,self.n)
        self.assertEqual(submit(self.response(),self.ledger,self.n),"uncertain")
