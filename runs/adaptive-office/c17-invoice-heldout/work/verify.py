#!/usr/bin/env python3
"""Independent verification of reconciliation outputs."""

import csv
import json
from decimal import Decimal, ROUND_HALF_UP

INPUT = "inputs/invoices.csv"
OUT_CSV = "outputs/reconciled.csv"
OUT_JSON = "outputs/reconciliation.json"

print("=== VERIFICATION CHECKS ===\n")

# --- Check 1: Read original input and collect expected missing fields ---
with open(INPUT, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    input_fieldnames = list(reader.fieldnames)
    input_rows = list(reader)

print(f"Input fieldnames: {input_fieldnames}")
print(f"Input row count: {len(input_rows)}")

# Expected missing fields from original input
expected_missing = []
for row in input_rows:
    blanks = [c for c in input_fieldnames if row.get(c, "").strip() == ""]
    if blanks:
        expected_missing.append({"invoice_id": row.get("invoice_id",""), "fields": sorted(blanks)})

print(f"Expected missing_fields ({len(expected_missing)}):")
for m in expected_missing:
    print(f"  {m}")

# --- Check 2: Read saved reconciliation.json ---
with open(OUT_JSON, encoding="utf-8") as f:
    result = json.load(f)

print(f"\nSaved reconciliation.json:")
print(f"  unique_invoice_count: {result['unique_invoice_count']} (type: {type(result['unique_invoice_count']).__name__})")
print(f"  total_due: {result['total_due']} (type: {type(result['total_due']).__name__})")
print(f"  duplicate_invoice_ids: {result['duplicate_invoice_ids']}")
print(f"  missing_fields: {result['missing_fields']}")
print(f"  incomplete_invoice_ids: {result['incomplete_invoice_ids']}")

# --- Check 3: Verify missing_fields matches expected ---
print("\n--- Check: missing_fields equality ---")
# Sort both for comparison
saved_missing = sorted(result['missing_fields'], key=lambda x: (x['invoice_id'], x['fields']))
expected_missing_sorted = sorted(expected_missing, key=lambda x: (x['invoice_id'], x['fields']))
if saved_missing == expected_missing_sorted:
    print("PASS: missing_fields matches expected from original input")
else:
    print("FAIL: missing_fields does NOT match expected")
    print(f"  Saved: {saved_missing}")
    print(f"  Expected: {expected_missing_sorted}")

# --- Check 4: Verify unique_invoice_count ---
print("\n--- Check: unique_invoice_count ---")
# Count unique invoice IDs in input
input_ids = [row.get('invoice_id','') for row in input_rows]
unique_input_ids = sorted(set(input_ids))
print(f"  Unique input IDs: {unique_input_ids} (count: {len(unique_input_ids)})")
if result['unique_invoice_count'] == len(unique_input_ids):
    print(f"PASS: unique_invoice_count = {result['unique_invoice_count']} matches {len(unique_input_ids)} unique input IDs")
else:
    print(f"FAIL: unique_invoice_count = {result['unique_invoice_count']} but expected {len(unique_input_ids)}")

# --- Check 5: Verify duplicate_invoice_ids ---
print("\n--- Check: duplicate_invoice_ids ---")
from collections import Counter
id_counts = Counter(input_ids)
expected_dups = sorted([iid for iid, cnt in id_counts.items() if cnt > 1])
print(f"  Expected duplicates: {expected_dups}")
if result['duplicate_invoice_ids'] == expected_dups:
    print(f"PASS: duplicate_invoice_ids = {result['duplicate_invoice_ids']} matches expected")
else:
    print(f"FAIL: duplicate_invoice_ids = {result['duplicate_invoice_ids']} but expected {expected_dups}")

# --- Check 6: Read reconciled CSV and verify ---
print("\n--- Check: reconciled.csv structure and content ---")
with open(OUT_CSV, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    output_fieldnames = list(reader.fieldnames)
    output_rows = list(reader)

print(f"  Output columns: {output_fieldnames}")
expected_cols = input_fieldnames + ["line_total"]
if output_fieldnames == expected_cols:
    print(f"PASS: output columns = {output_fieldnames} (matches input + line_total)")
else:
    print(f"FAIL: output columns = {output_fieldnames}, expected {expected_cols}")

print(f"  Output row count: {len(output_rows)}")
if len(output_rows) == result['unique_invoice_count']:
    print(f"PASS: output row count = {len(output_rows)} matches unique_invoice_count")
else:
    print(f"FAIL: output row count = {len(output_rows)} but unique_invoice_count = {result['unique_invoice_count']}")

# --- Check 7: Verify each line_total independently ---
print("\n--- Check: line_total arithmetic (Decimal + ROUND_HALF_UP) ---")
all_arith_ok = True
total_check = Decimal("0")
for row in output_rows:
    iid = row['invoice_id']
    qty_str = row['quantity']
    price_str = row['unit_price']
    line_total_str = row['line_total']
    
    qty = Decimal(qty_str) if qty_str.strip() != "" else None
    price = Decimal(price_str) if price_str.strip() != "" else None
    
    if qty is None or price is None:
        # Incomplete - line_total should be blank
        if line_total_str == "":
            print(f"  {iid}: PASS (incomplete, line_total blank)")
        else:
            print(f"  {iid}: FAIL (incomplete but line_total = '{line_total_str}', expected blank)")
            all_arith_ok = False
    else:
        expected_lt = (qty * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if line_total_str == str(expected_lt):
            print(f"  {iid}: PASS (qty={qty}, price={price}, line_total={line_total_str} == {expected_lt})")
            total_check += expected_lt
        else:
            print(f"  {iid}: FAIL (qty={qty}, price={price}, line_total='{line_total_str}' but expected '{expected_lt}')")
            all_arith_ok = False

if all_arith_ok:
    print(f"\n  All line_total arithmetic checks PASSED")
    print(f"  Computed total_due: {total_check}")
else:
    print(f"\n  Some line_total arithmetic checks FAILED")

# --- Check 8: Verify total_due ---
print("\n--- Check: total_due ---")
saved_total = Decimal(result['total_due'])
if saved_total == total_check:
    print(f"PASS: total_due = {result['total_due']} matches computed {total_check}")
else:
    print(f"FAIL: total_due = {result['total_due']} but computed {total_check}")

# --- Check 9: Verify incomplete_invoice_ids ---
print("\n--- Check: incomplete_invoice_ids ---")
expected_incomplete = sorted([row['invoice_id'] for row in output_rows if row['line_total'] == ""])
print(f"  Expected incomplete IDs (from output): {expected_incomplete}")
if result['incomplete_invoice_ids'] == expected_incomplete:
    print(f"PASS: incomplete_invoice_ids = {result['incomplete_invoice_ids']} matches")
else:
    print(f"FAIL: incomplete_invoice_ids = {result['incomplete_invoice_ids']} but expected {expected_incomplete}")

# --- Check 10: Verify all original fields preserved ---
print("\n--- Check: original field preservation ---")
for row in output_rows:
    iid = row['invoice_id']
    orig_row = next(r for r in input_rows if r['invoice_id'] == iid)
    for col in input_fieldnames:
        orig_val = orig_row.get(col, "")
        out_val = row[col]
        if orig_val == out_val:
            pass  # OK
        else:
            print(f"  FAIL: {iid}.{col}: orig='{orig_val}' out='{out_val}'")
    print(f"  {iid}: all original fields preserved")

print("\n=== VERIFICATION COMPLETE ===")
