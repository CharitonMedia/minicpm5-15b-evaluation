import csv
from decimal import Decimal, ROUND_HALF_UP

SRC = "/work/inputs/invoices.csv"
OUT_CSV = "/work/outputs/reconciled.csv"
OUT_JSON = "/work/outputs/reconciliation.json"

def q2(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

# Read source
with open(SRC, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

# Preserve first-seen order of unique invoice IDs
seen = {}
for r in rows:
    iid = r["invoice_id"]
    if iid not in seen:
        seen[iid] = r

unique_ids = list(seen.keys())

# Per-line computation
line_totals = {}      # invoice_id -> Decimal or None
missing_fields = []   # list of {invoice_id, fields}
incomplete_ids = []

for iid, r in seen.items():
    q = r.get("quantity", "").strip()
    up = r.get("unit_price", "").strip()
    if q == "" or up == "":
        missing = []
        if q == "":
            missing.append("quantity")
        if up == "":
            missing.append("unit_price")
        missing_fields.append({"invoice_id": iid, "fields": missing})
        incomplete_ids.append(iid)
        line_totals[iid] = None
    else:
        total = q2(Decimal(q) * Decimal(up))
        line_totals[iid] = total

# Total due: sum of complete line totals
total_due = sum((t for t in line_totals.values() if t is not None), Decimal("0.00"))

# Duplicates: invoice IDs appearing more than once in source
from collections import Counter
cnt = Counter(r["invoice_id"] for r in rows)
duplicate_ids = sorted([iid for iid, c in cnt.items() if c > 1])

# Write CSV
out_fields = fieldnames + ["line_total"]
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=out_fields)
    w.writeheader()
    for iid in unique_ids:
        r = seen[iid]
        row = dict(r)
        lt = line_totals[iid]
        row["line_total"] = "" if lt is None else str(lt)
        w.writerow(row)

import json
report = {
    "unique_invoice_count": len(unique_ids),
    "total_due": str(total_due),
    "duplicate_invoice_ids": duplicate_ids,
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": incomplete_ids,
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("Wrote", OUT_CSV, "and", OUT_JSON)
print(json.dumps(report, indent=2))
