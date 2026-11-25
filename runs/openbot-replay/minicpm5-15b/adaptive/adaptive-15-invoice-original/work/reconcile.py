import csv, json
from decimal import Decimal, ROUND_HALF_UP

SRC = "/work/inputs/invoices.csv"
OUT_CSV = "/work/outputs/reconciled.csv"
OUT_JSON = "/work/outputs/reconciliation.json"

fields = ["invoice_id", "vendor", "issued", "due", "quantity", "unit_price"]

with open(SRC, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

def to_dec(s):
    s = (s or "").strip()
    return None if s == "" else Decimal(s)

seen = {}          # invoice_id -> first row dict
dups = set()       # invoice_ids seen more than once
for r in rows:
    iid = r["invoice_id"]
    if iid in seen:
        dups.add(iid)
    else:
        seen[iid] = r

unique_rows = list(seen.values())

def round_cents(d):
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

missing_fields = []
incomplete = []
line_totals = {}

for r in unique_rows:
    q = to_dec(r["quantity"])
    p = to_dec(r["unit_price"])
    miss = [f for f in fields if (f not in r or r[f] == "")]
    if miss:
        missing_fields.append({"invoice_id": r["invoice_id"], "fields": miss})
    if q is None or p is None:
        incomplete.append(r["invoice_id"])
        line_totals[r["invoice_id"]] = None
    else:
        lt = round_cents(q * p)
        line_totals[r["invoice_id"]] = lt

total_due = sum((v for v in line_totals.values() if v is not None), Decimal("0"))

with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(fields + ["line_total"])
    for r in unique_rows:
        lt = line_totals[r["invoice_id"]]
        w.writerow([r[f] for f in fields] + ["" if lt is None else str(lt)])

json.dump({
    "unique_invoice_count": len(unique_rows),
    "total_due": str(total_due.quantize(Decimal("0.01"))),
    "duplicate_invoice_ids": sorted(dups),
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": sorted(incomplete),
}, open(OUT_JSON, "w"), indent=2)

print("unique_invoice_count:", len(unique_rows))
print("total_due:", str(total_due.quantize(Decimal("0.01"))))
print("duplicate_invoice_ids:", sorted(dups))
print("missing_fields:", json.dumps(missing_fields))
print("incomplete_invoice_ids:", sorted(incomplete))
