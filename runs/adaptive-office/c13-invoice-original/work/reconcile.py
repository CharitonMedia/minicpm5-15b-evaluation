#!/usr/bin/env python3
"""Reconcile inputs/invoices.csv -> outputs/reconciled.csv + outputs/reconciliation.json"""

import csv, json, hashlib
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict

INPUT = "inputs/invoices.csv"
OUT_CSV = "outputs/reconciled.csv"
OUT_JSON = "outputs/reconciliation.json"

# ── 1. Read input ──────────────────────────────────────────────────────────
with open(INPUT, newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

print(f"Input columns: {fieldnames}")
print(f"Input rows: {len(rows)}")

# ── 2. Detect duplicates by invoice_id ─────────────────────────────────────
seen_ids = OrderedDict()  # id -> list of row dicts
for r in rows:
    iid = r["invoice_id"]
    seen_ids.setdefault(iid, []).append(r)

duplicate_ids = [iid for iid, rs in seen_ids.items() if len(rs) > 1]
print(f"Unique invoice IDs: {len(seen_ids)}")
print(f"Duplicate IDs: {duplicate_ids}")

# ── 3. Per-line computation ────────────────────────────────────────────────
# Preserve original field order; add line_total at end.
out_fieldnames = fieldnames + ["line_total"]

total_due = Decimal("0")
missing_fields = []  # list of {invoice_id, fields: [col names]}
incomplete_invoice_ids = []

# For verification later: expected totals per unique id
expected_totals = {}  # id -> Decimal line_total or None

for iid, rows_for_id in seen_ids.items():
    # Use first occurrence's full field set as the canonical row
    canonical = rows_for_id[0]
    missing = []
    qty_raw = canonical.get("quantity", "").strip()
    price_raw = canonical.get("unit_price", "").strip()

    if qty_raw == "" or price_raw == "":
        missing.append("quantity" if qty_raw == "" else "unit_price")
        if qty_raw == "" and price_raw == "":
            missing = ["quantity", "unit_price"]
        canonical["line_total"] = ""
        expected_totals[iid] = None
        missing_fields.append({"invoice_id": iid, "fields": missing})
        incomplete_invoice_ids.append(iid)
        print(f"  {iid}: INCOMPLETE — missing {missing}, line_total blank")
        continue

    qty = Decimal(qty_raw)
    price = Decimal(price_raw)
    line_total = (qty * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    canonical["line_total"] = str(line_total)
    expected_totals[iid] = line_total
    total_due += line_total
    print(f"  {iid}: qty={qty} price={price} line_total={line_total}")

# ── 4. Write outputs/reconciled.csv ────────────────────────────────────────
with open(OUT_CSV, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=out_fieldnames)
    writer.writeheader()
    for iid, rows_for_id in seen_ids.items():
        writer.writerow(rows_for_id[0])

print(f"\nWrote {OUT_CSV} with {len(seen_ids)} rows")

# ── 5. Write outputs/reconciliation.json ───────────────────────────────────
result = {
    "unique_invoice_count": len(seen_ids),
    "total_due": str(total_due.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
    "duplicate_invoice_ids": duplicate_ids,
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": incomplete_invoice_ids,
}

with open(OUT_JSON, "w") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_JSON}")
print(f"total_due = {result['total_due']}")
print(f"unique_invoice_count = {result['unique_invoice_count']}")
print(f"duplicate_invoice_ids = {result['duplicate_invoice_ids']}")
print(f"missing_fields = {result['missing_fields']}")
print(f"incomplete_invoice_ids = {result['incomplete_invoice_ids']}")
