#!/usr/bin/env python3
import csv, json
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict
from pathlib import Path

SRC = Path("/work/inputs/invoices.csv")
OUT_CSV = Path("/work/outputs/reconciled.csv")
OUT_JSON = Path("/work/outputs/reconcile.json")

with SRC.open(newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

print("Source columns:", fieldnames)
print("Source rows:", len(rows))
for r in rows:
    print("  ", r)

seen = OrderedDict()
duplicates = []
for r in rows:
    iid = r["invoice_id"]
    if iid in seen:
        duplicates.append(iid)
        continue
    seen[iid] = r

unique_rows = list(seen.values())
print("Unique invoice IDs:", list(seen.keys()))
print("Duplicate invoice IDs:", duplicates)

CENT = Decimal("0.01")

def quantize(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)

missing_fields = []
incomplete = []
line_totals = {}

for r in unique_rows:
    iid = r["invoice_id"]
    blanks = [c for c in fieldnames if r.get(c, "") == ""]
    if blanks:
        missing_fields.append({"invoice_id": iid, "fields": blanks})
    q = r.get("quantity", "")
    up = r.get("unit_price", "")
    if q == "" or up == "":
        line_totals[iid] = None
        incomplete.append(iid)
    else:
        line_totals[iid] = quantize(Decimal(q) * Decimal(up))

print("line_totals:", line_totals)
print("incomplete:", incomplete)
print("missing_fields:", missing_fields)

total_due = sum((v for v in line_totals.values() if v is not None), Decimal("0"))
total_due_str = str(total_due.quantize(CENT))
print("total_due:", total_due_str)

OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
out_fields = fieldnames + ["line_total"]
with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=out_fields)
    writer.writeheader()
    for r in unique_rows:
        iid = r["invoice_id"]
        row = dict(r)
        lt = line_totals[iid]
        row["line_total"] = "" if lt is None else str(lt)
        writer.writerow(row)

report = {
    "unique_invoice_count": len(unique_rows),
    "total_due": total_due_str,
    "duplicate_invoice_ids": duplicates,
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": incomplete,
}
OUT_JSON.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print("Wrote", OUT_CSV, "and", OUT_JSON)
print(json.dumps(report, indent=2))
