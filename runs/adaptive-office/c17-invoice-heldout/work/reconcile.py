#!/usr/bin/env python3
"""Reconcile invoices.csv using Decimal and per-line ROUND_HALF_UP to cents."""

import csv
import json
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

INPUT = "inputs/invoices.csv"
OUT_CSV = "outputs/reconciled.csv"
OUT_JSON = "outputs/reconciliation.json"

# --- Read and parse input ---
with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

print(f"Input columns: {fieldnames}")
print(f"Input rows: {len(rows)}")

# --- Step 1: Collect ALL blank fields for EVERY record (including duplicates and incomplete) ---
missing_fields = []  # list of {invoice_id, fields: [...]}
for row in rows:
    blanks = []
    for col in fieldnames:
        val = row.get(col, "")
        if val is None or val.strip() == "":
            blanks.append(col)
    if blanks:
        missing_fields.append({"invoice_id": row.get("invoice_id", ""), "fields": blanks})

print(f"Missing fields entries: {len(missing_fields)}")
for m in missing_fields:
    print(f"  {m}")

# --- Step 2: Deduplicate by invoice_id (keep first occurrence) ---
seen_ids = set()
unique_rows = []
duplicate_ids = []
for row in rows:
    iid = row.get("invoice_id", "")
    if iid in seen_ids:
        duplicate_ids.append(iid)
        continue
    seen_ids.add(iid)
    unique_rows.append(row)

# Deduplicate duplicate_ids list (unique values)
duplicate_ids = sorted(set(duplicate_ids))
print(f"Unique rows: {len(unique_rows)}")
print(f"Duplicate invoice IDs: {duplicate_ids}")

# --- Step 3: Compute line_total per unique row using Decimal + ROUND_HALF_UP ---
def parse_decimal(val):
    """Parse a string to Decimal, returning None if blank/invalid."""
    if val is None or val.strip() == "":
        return None
    try:
        return Decimal(val.strip())
    except InvalidOperation:
        return None

def quantize_cents(d):
    """Round Decimal to 2 decimal places using ROUND_HALF_UP."""
    if d is None:
        return None
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

incomplete_invoice_ids = []
total_due = Decimal("0")
reconciled_rows = []

for row in unique_rows:
    iid = row.get("invoice_id", "")
    qty_str = row.get("quantity", "")
    price_str = row.get("unit_price", "")
    
    qty = parse_decimal(qty_str)
    price = parse_decimal(price_str)
    
    if qty is None or price is None:
        # Incomplete: leave line_total blank, exclude from total_due
        line_total = None
        incomplete_invoice_ids.append(iid)
    else:
        line_total_raw = qty * price
        line_total = quantize_cents(line_total_raw)
        total_due += line_total
    
    reconciled_rows.append({
        "invoice_id": iid,
        "vendor": row.get("vendor", ""),
        "issued": row.get("issued", ""),
        "due": row.get("due", ""),
        "quantity": qty_str if qty_str.strip() != "" else "",
        "unit_price": price_str if price_str.strip() != "" else "",
        "line_total": "" if line_total is None else str(line_total)
    })

# Sort by invoice_id for stable output
reconciled_rows.sort(key=lambda r: r["invoice_id"])

print(f"\nReconciled rows ({len(reconciled_rows)}):")
for r in reconciled_rows:
    print(f"  {r['invoice_id']}: qty={r['quantity']!r} price={r['unit_price']!r} line_total={r['line_total']!r}")

print(f"\nIncomplete invoice IDs: {incomplete_invoice_ids}")
print(f"Total due: {total_due} -> {str(total_due)}")

# --- Step 4: Write outputs/reconciled.csv ---
import os
os.makedirs("outputs", exist_ok=True)

out_fieldnames = fieldnames + ["line_total"]
with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=out_fieldnames)
    writer.writeheader()
    for r in reconciled_rows:
        writer.writerow(r)

print(f"\nWrote {OUT_CSV}")

# --- Step 5: Write outputs/reconciliation.json ---
result = {
    "unique_invoice_count": len(unique_rows),
    "total_due": str(total_due),
    "duplicate_invoice_ids": duplicate_ids,
    "missing_fields": missing_fields,
    "incomplete_invoice_ids": sorted(incomplete_invoice_ids)
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)

print(f"Wrote {OUT_JSON}")
print(json.dumps(result, indent=2))
