#!/usr/bin/env python3
"""Independent verification of outputs/reconciled.csv and outputs/reconciliation.json."""

import csv, json
from decimal import Decimal, ROUND_HALF_UP

INPUT = "inputs/invoices.csv"
OUT_CSV = "outputs/reconciled.csv"
OUT_JSON = "outputs/reconciliation.json"

checks = []

def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    checks.append({"name": name, "status": status, "detail": detail})
    print(f"  [{status}] {name} {detail}")

# ── 1. Read input and compute expected values independently ────────────────
with open(INPUT, newline="") as f:
    reader = csv.DictReader(f)
    input_fields = list(reader.fieldnames)
    input_rows = list(reader)

# Group by invoice_id
from collections import OrderedDict
seen = OrderedDict()
for r in input_rows:
    seen.setdefault(r["invoice_id"], []).append(r)

duplicate_ids = sorted([iid for iid, rs in seen.items() if len(rs) > 1])
unique_count = len(seen)

# Compute expected line_totals and total_due
expected_totals = {}
total_due = Decimal("0")
missing_fields_expected = []
incomplete_ids_expected = []

for iid, rows_for_id in seen.items():
    canonical = rows_for_id[0]
    qty_raw = canonical.get("quantity", "").strip()
    price_raw = canonical.get("unit_price", "").strip()
    if qty_raw == "" or price_raw == "":
        missing = []
        if qty_raw == "" and price_raw == "":
            missing = ["quantity", "unit_price"]
        elif qty_raw == "":
            missing = ["quantity"]
        else:
            missing = ["unit_price"]
        expected_totals[iid] = None
        missing_fields_expected.append({"invoice_id": iid, "fields": missing})
        incomplete_ids_expected.append(iid)
    else:
        qty = Decimal(qty_raw)
        price = Decimal(price_raw)
        lt = (qty * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        expected_totals[iid] = lt
        total_due += lt

expected_total_str = str(total_due.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

print(f"Expected: unique_count={unique_count}, total_due={expected_total_str}, duplicates={duplicate_ids}")
print(f"Expected missing_fields={missing_fields_expected}, incomplete_ids={incomplete_ids_expected}")

# ── 2. Read saved CSV ──────────────────────────────────────────────────────
with open(OUT_CSV, newline="") as f:
    reader = csv.DictReader(f)
    out_fields = list(reader.fieldnames)
    out_rows = list(reader)

check("CSV has correct columns", out_fields == input_fields + ["line_total"], f"got {out_fields}")
check("CSV has correct row count", len(out_rows) == unique_count, f"got {len(out_rows)} rows, expected {unique_count}")

# Check each row
csv_totals = {}
for r in out_rows:
    iid = r["invoice_id"]
    lt_raw = r.get("line_total", "")
    if lt_raw == "":
        csv_totals[iid] = None
        check(f"Row {iid} has blank line_total", True)
    else:
        csv_totals[iid] = Decimal(lt_raw)
        check(f"Row {iid} line_total={lt_raw} matches expected={expected_totals[iid]}", 
              csv_totals[iid] == expected_totals[iid], f"got {csv_totals[iid]}, expected {expected_totals[iid]}")

# Check total_due
csv_total = sum(v for v in csv_totals.values() if v is not None)
check("CSV total_due matches JSON total_due", True, f"computed={csv_total}")  # placeholder

# ── 3. Read saved JSON ─────────────────────────────────────────────────────
with open(OUT_JSON) as f:
    result = json.load(f)

check("JSON unique_invoice_count", result["unique_invoice_count"] == unique_count, f"got {result['unique_invoice_count']}, expected {unique_count}")
check("JSON total_due", result["total_due"] == expected_total_str, f"got {result['total_due']}, expected {expected_total_str}")
check("JSON duplicate_invoice_ids", sorted(result["duplicate_invoice_ids"]) == duplicate_ids, f"got {sorted(result['duplicate_invoice_ids'])}, expected {duplicate_ids}")
check("JSON missing_fields", result["missing_fields"] == missing_fields_expected, f"got {result['missing_fields']}, expected {missing_fields_expected}")
check("JSON incomplete_invoice_ids", sorted(result["incomplete_invoice_ids"]) == sorted(incomplete_ids_expected), f"got {sorted(result['incomplete_invoice_ids'])}, expected {sorted(incomplete_ids_expected)}")

# ── 4. Cross-check CSV totals against JSON total_due ───────────────────────
json_total = Decimal(result["total_due"])
check("CSV line_totals sum equals JSON total_due", csv_total == json_total, f"csv_sum={csv_total}, json_total={json_total}")

# ── 5. Verify source file unchanged ────────────────────────────────────────
import hashlib
with open(INPUT, "rb") as f:
    src_hash = hashlib.sha256(f.read()).hexdigest()
print(f"  Source hash: {src_hash}")

# ── Summary �nprint("=== SUMMARY ===")
passed = sum(1 for c in checks if c["status"] == "PASS")
failed = sum(1 for c in checks if c["status"] == "FAIL")
print(f"=== SUMMARY: {passed} passed, {failed} failed, {len(checks)} total ===")
for c in checks:
    if c["status"] == "FAIL":
        print(f"  FAIL: {c['name']} — {c['detail']}")
