"""Pure preview: no writes, network, or ledger claims."""
from collections import Counter
from decimal import Decimal, InvalidOperation
from normalize import normalize

def preview(rows, *, instance, company, journal, existing):
    counts=Counter()
    totals={"income":Decimal("0"),"expense":Decimal("0")}
    items=[]
    seen={}
    for row in rows:
        key=None
        try:
            n=normalize(row,instance=instance,company=company,journal=journal)
            key,digest=n["external_key"],n["payload_hash"]
            if key in seen:
                state="duplicate_input" if seen[key]==digest else "conflict_input"
            elif key in existing:
                old=existing[key]
                state="conflict" if old["hash"]!=digest else ("confirmed" if old["state"]=="confirmed" else "uncertain")
            else:
                state="eligible"
            seen.setdefault(key,digest)
            if state=="eligible":
                p=n["payload"]
                totals[p["nature"]]+=Decimal(p["amount"])
        except (ValueError,KeyError,TypeError,InvalidOperation):
            state="quarantine"
        counts[state]+=1
        items.append({"external_key":key,"state":state})
    return {"company":company,"journal":journal,"currency":"BRL","counts":dict(counts),"eligible_totals":{k:format(v,".2f") for k,v in totals.items()},"items":items,"safe_to_apply":False}
