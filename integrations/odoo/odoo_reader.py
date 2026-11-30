"""Read-only JSON-2 contract; transport injected, no credentials or live calls."""
from decimal import Decimal

FIELDS = ["id","company_id","journal_id","date","amount","currency_id","is_reconciled","move_id"]

class OdooReader:
    def __init__(self, transport, company, journal):
        if type(company) is not int or type(journal) is not int or min(company,journal)<1:
            raise ValueError("explicit company and journal required")
        self.transport,self.company,self.journal=transport,company,journal

    def page(self, after=0, limit=100):
        if type(after) is not int or after<0 or type(limit) is not int or not 1<=limit<=100:
            raise ValueError("invalid pagination")
        body={"domain":[["company_id","=",self.company],["journal_id","=",self.journal],["id",">",after]],"fields":FIELDS,"order":"id asc","limit":limit,"context":{"allowed_company_ids":[self.company]}}
        rows=self.transport("POST","/json/2/account.bank.statement.line/search_read",body,timeout=10)
        if not isinstance(rows,list) or len(rows)>limit:
            raise ValueError("invalid page")
        previous=after
        for row in rows:
            if type(row["id"]) is not int or row["id"]<=previous or row["company_id"][0]!=self.company or row["journal_id"][0]!=self.journal:
                raise ValueError("scope or pagination violation")
            previous=row["id"]
        return rows

def candidate(row, *, currency_by_id, transfer_classification):
    """Classification must come from separately validated accounting evidence."""
    return {"id":row["id"],"company_id":row["company_id"][0],"journal_id":row["journal_id"][0],"date":row["date"],"amount":str(Decimal(str(row["amount"]))),"currency":currency_by_id[row["currency_id"][0]],"reconciled":row["is_reconciled"] is True,"transfer":transfer_classification.get(row["id"])}
