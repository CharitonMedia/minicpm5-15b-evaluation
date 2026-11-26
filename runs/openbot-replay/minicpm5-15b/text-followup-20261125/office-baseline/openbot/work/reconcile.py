#!/usr/bin/env python3
"""Reconcile inputs/invoices.csv -> outputs/reconciled.csv + outputs/reconciliation.json"""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict

INPUT = "/work/inputs/invoices.csv"
OUT_CSV = "/work/outputs/reconciled.csv"
OUT_JSON = "/work/outputs/reconciliation.json"

CENT = Decimal("0.01")

def quantize(x):
    return x.quantize(CENT, rounding=ROUND_HALF_UP)

def main():
    rows = []
    with open(INPUT, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames)
        for r in reader:
            rows.append(r)

    # Identify duplicates: exact duplicate invoice_id rows
    seen_ids = OrderedDict()  # id -> list of row dicts
    for r in rows:
        iid = r["invoice_id"]
        seen_ids.setdefault(iid, []).append(r)

    duplicate_invoice_ids = [iid for iid, rs in seen_ids.items() if len(rs) > 1]

    # Build one row per unique invoice ID (first occurrence preserves original fields)
    unique_rows = OrderedDict()
    for iid, rs in seen_ids.items():
        unique_rows[iid] = rs[0]

    # Compute line_total per unique row
    missing_fields = []
    incomplete_invoice_ids = []
    total_due = Decimal("0")

    output_rows = []
    for iid, r in unique_rows.items():
        # Check for missing quantity or unit_price (incompleteness criteria for total_due exclusion)
        q_raw = r.get("quantity", "").strip()
        up_raw = r.get("unit_price", "").strip()
        missing_for_incompleteness = []
        if q_raw == "":
            missing_for_incompleteness.append("quantity")
        if up_raw == "":
            missing_for_incompleteness.append("unit_price")
        if missing_for_incompleteness:
            incomplete_invoice_ids.append(iid)
            line_total = ""  # blank
        else:
            q = Decimal(q_raw)
            up = Decimal(up_raw)
            lt = quantize(q * up)
            line_total = str(lt)
            total_due += lt

        # ALL blank original fields for missing_fields reporting (coverage contract)
        all_blanks = [f for f in fieldnames if r.get(f, "").strip() == ""]
        if all_blanks:
            missing_fields.append({"invoice_id": iid, "fields": all_blanks})

        out = dict(r)
        out["line_total"] = line_total
        output_rows.append(out)

    # Write CSV
    out_fieldnames = fieldnames + ["line_total"]
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fieldnames)
        writer.writeheader()
        for r in output_rows:
            writer.writerow(r)

    # Write JSON
    result = {
        "unique_invoice_count": len(unique_rows),
        "total_due": str(quantize(total_due)),
        "duplicate_invoice_ids": duplicate_invoice_ids,
        "missing_fields": missing_fields,
        "incomplete_invoice_ids": incomplete_invoice_ids,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print("unique_invoice_count:", len(unique_rows))
    print("total_due:", str(quantize(total_due)))
    print("duplicate_invoice_ids:", duplicate_invoice_ids)
    print("missing_fields:", missing_fields)
    print("incomplete_invoice_ids:", incomplete_invoice_ids)
    print("--- output_rows ---")
    for r in output_rows:
        print(r)

if __name__ == "__main__":
    main()
