"""Pure, offline Odoo statement-line normalization. No network or writes."""
from decimal import Decimal
from datetime import date
import hashlib
import json

def normalize(row, *, instance, company, journal):
    if not instance or row["company_id"] != company or row["journal_id"] != journal:
        raise ValueError("scope mismatch")
    if not row.get("reconciled") or row.get("transfer") is not False:
        raise ValueError("unreconciled or ambiguous transfer")
    if not isinstance(row["amount"], str):
        raise ValueError("decimal string required")
    amount = Decimal(row["amount"])
    if not amount.is_finite() or not amount:
        raise ValueError("invalid amount")
    if row["currency"] != "BRL" or amount != amount.quantize(Decimal("0.01")):
        raise ValueError("unsupported currency or precision")
    key = json.dumps([instance, company, journal, "account.bank.statement.line", row["id"]], separators=(",", ":"))
    payload = {"date": date.fromisoformat(row["date"]).isoformat(), "amount": format(abs(amount), ".2f"), "nature": "income" if amount > 0 else "expense", "currency": "BRL"}
    return {"external_key": hashlib.sha256(key.encode()).hexdigest(), "payload": payload, "payload_hash": hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()}
