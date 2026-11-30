"""Offline recovery evidence; never writes to Sure or Odoo."""
from decimal import Decimal, InvalidOperation
from uuid import UUID

def inspect(normalized, account_id, matches):
    p=normalized["payload"]
    if len(matches)!=1:
        return {"state":"missing" if not matches else "ambiguous","target":None}
    r=matches[0]
    try:
        expected=Decimal(p["amount"])*(-1 if p["nature"]=="income" else 1)
        valid=(UUID(r["account"]["id"])==UUID(account_id)
            and r["external_id"]==normalized["external_key"]
            and r["source"]=="blue_odoo"
            and r["date"]==p["date"] and r["currency"]==p["currency"]
            and Decimal(r["amount_decimal"])==expected)
        target=str(UUID(r["id"]))
    except (KeyError,TypeError,ValueError,InvalidOperation,AttributeError):
        valid=False
        target=None
    return {"state":"verified" if valid else "conflict","target":target if valid else None}

def recover(ledger, normalized, account_id, matches, *, approved=False):
    evidence=inspect(normalized,account_id,matches)
    if approved is True and evidence["state"]=="verified":
        ledger.confirm(normalized["external_key"],normalized["payload_hash"],evidence["target"])
        return {**evidence,"ledger_updated":True}
    return {**evidence,"ledger_updated":False}
