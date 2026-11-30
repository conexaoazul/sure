"""Transport-injected Sure client. No automatic retries or live transport."""
from decimal import Decimal
from uuid import UUID

class SureClient:
    def __init__(self, transport, account_id):
        self.transport = transport
        self.account_id = str(UUID(account_id))

    def create(self, normalized):
        p = normalized["payload"]
        body = {"transaction": {**p, "account_id": self.account_id,
                "external_id": normalized["external_key"], "source": "blue_odoo",
                "name": "Odoo statement transaction"}}
        status, result = self.transport("POST", "/api/v1/transactions", body, timeout=10)
        if status not in (200, 201):
            raise RuntimeError("Sure write not confirmed: HTTP %s" % status)
        expected = Decimal(p["amount"]) * (-1 if p["nature"] == "income" else 1)
        if (str(UUID(result["account"]["id"])) != self.account_id
                or result["date"] != p["date"] or result["currency"] != p["currency"]
                or Decimal(result["amount_decimal"]) != expected):
            raise ValueError("Sure response differs from requested transaction")
        return str(UUID(result["id"]))

def submit(client, ledger, normalized):
    key, digest = normalized["external_key"], normalized["payload_hash"]
    state = ledger.claim(key, digest)
    if state != "claimed":
        return state
    target = client.create(normalized)
    ledger.confirm(key, digest, target)
    return "confirmed"
