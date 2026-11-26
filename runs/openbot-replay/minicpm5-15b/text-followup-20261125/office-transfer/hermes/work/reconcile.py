import csv
from decimal import Decimal, ROUND_HALF_UP

INPUT = "/work/inputs/invoices.csv"
OUT_CSV = "/work/outputs/reconciled.csv"
OUT_JSON = "/work/outputs/reconciliation.json"

def q2(x):
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

rows = []
with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    for r in reader:
        rows.append(r)

# Track duplicates: invoice_id -> count
from collections import OrderedDict
id_counts = OrderedDict()
for r in rows:
    iid = r["invoice_id"]
    id_counts[iid] = id_counts.get(iid, 0) + 1

duplicate_ids = [iid for iid, c in id_counts.items() if c > 1]

# Build unique rows (first occurrence wins for duplicates)
seen = set()
unique_rows = []
for r in rows:
    iid = r["invoice_id"]
    if iid in seen:
        continue
    seen.add(iid)
    unique_rows.append(r)

# Compute line_total, missing fields, incomplete flags
missing_fields = []
incomplete_ids = []
total_due = Decimal("0")

out_fieldnames = fieldnames + ["line_total"]
out_rows = []

for r in unique_rows:
    iid = r["invoice_id"]
    # Find blank cells
    blanks = [col for col in fieldnames if r[col].strip() == ""]
    if blanks:
        missing_fields.append({"invoice_id": iid, "fields": blanks})
    
    qty_s = r["quantity"].strip()
    price_s = r["unit_price"].strip()
    
    incomplete = False
    line_total = None
    if qty_s == "" or price_s == "":
        incomplete = True
        incomplete_ids.append(iid)
        line_total_str = ""
    else:
        qty = Decimal(qty_s)
        price = Decimal(price_s)
        lt = q2(qty * price)
        line_total = lt
        line_total_str = str(lt)
        total_due += lt
    
    out_row = dict(r)
    out_row["line_total"] = line_total_str
    out_rows.append(out_row)

total_due_str = str(q2(total_due))

# Write CSV
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=out_fieldnames)
    writer.writeheader()
    for r in out_rows:
        writer.writerow(r)

# Write JSON
import json
report = {
    "unique_invoice_count": len(unique_rows),
    "total_due": total_due_str,
    "duplicate_invoice_ids": duplicate_ids,
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": incomplete_ids,
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("=== reconciled.csv ===")
with open(OUT_CSV) as f:
    print(f.read())
print("=== reconciliation.json ===")
print(json.dumps(report, indent=2))
