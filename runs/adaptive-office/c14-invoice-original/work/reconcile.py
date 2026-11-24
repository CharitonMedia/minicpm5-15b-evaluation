#!/usr/bin/env python3
"""Reconcile invoices.csv: deduplicate, compute line_totals with Decimal ROUND_HALF_UP, produce outputs."""

import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from collections import OrderedDict
from pathlib import Path

WORK = Path("/home/patrick/benchmarks/minicpm5-15b-evaluation/runs/adaptive-office/c14-invoice-original/work")
INPUT = WORK / "inputs" / "invoices.csv"
OUT_CSV = WORK / "outputs" / "reconciled.csv"
OUT_JSON = WORK / "outputs" / "reconciliation.json"

def round_cents(d: Decimal) -> Decimal:
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

def main():
    # Read input
    with open(INPUT, newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    print(f"Input columns: {fieldnames}")
    print(f"Input rows: {len(rows)}")

    # Identify duplicates: exact duplicate rows (all fields identical)
    seen = OrderedDict()  # invoice_id -> first row dict
    duplicate_ids = set()
    # We need to detect exact duplicate rows. Track (invoice_id, tuple of all field values)
    row_signatures = {}
    for row in rows:
        sig = (row["invoice_id"],) + tuple(row.get(c, "") for c in fieldnames[1:])
        if sig in row_signatures:
            duplicate_ids.add(sig[0])  # invoice_id is duplicated
        else:
            row_signatures[sig] = row
            seen[sig[0]] = row

    print(f"Unique invoice IDs: {list(seen.keys())}")
    print(f"Duplicate invoice IDs: {sorted(duplicate_ids)}")

    # Compute line_total for each unique invoice
    output_rows = []
    missing_fields = []
    incomplete_invoice_ids = []
    total_due = Decimal("0")

    for inv_id, row in seen.items():
        # Check for missing fields (blank values in any column)
        blank_fields = [c for c in fieldnames if row.get(c, "") == ""]
        if blank_fields:
            missing_fields.append({"invoice_id": inv_id, "fields": blank_fields})

        # Check if quantity or unit_price is missing
        qty_str = row.get("quantity", "").strip()
        price_str = row.get("unit_price", "").strip()

        if qty_str == "" or price_str == "":
            # Incomplete: leave line_total blank, exclude from total_due
            incomplete_invoice_ids.append(inv_id)
            output_rows.append({
                "invoice_id": inv_id,
                "vendor": row.get("vendor", ""),
                "issued": row.get("issued", ""),
                "due": row.get("due", ""),
                "quantity": qty_str,
                "unit_price": price_str,
                "line_total": "",
            })
            continue

        qty = Decimal(qty_str)
        price = Decimal(price_str)
        line_total = round_cents(qty * price)
        total_due += line_total

        output_rows.append({
            "invoice_id": inv_id,
            "vendor": row.get("vendor", ""),
            "issued": row.get("issued", ""),
            "due": row.get("due", ""),
            "quantity": qty_str,
            "unit_price": price_str,
            "line_total": str(line_total),
        })

    # Write CSV
    out_fieldnames = fieldnames + ["line_total"]
    with open(OUT_CSV, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_fieldnames)
        writer.writeheader()
        for r in output_rows:
            writer.writerow(r)

    print(f"Wrote {OUT_CSV} with {len(output_rows)} rows")

    # Write JSON
    result = {
        "unique_invoice_count": len(seen),
        "total_due": str(total_due),
        "duplicate_invoice_ids": sorted(duplicate_ids),
        "missing_fields": missing_fields,
        "incomplete_invoice_ids": sorted(incomplete_invoice_ids),
    }
    with open(OUT_JSON, "w") as f:
        json.dump(result, f, indent=2)

    print(f"Wrote {OUT_JSON}")
    print(f"total_due = {result['total_due']}")
    print(f"unique_invoice_count = {result['unique_invoice_count']}")
    print(f"duplicate_invoice_ids = {result['duplicate_invoice_ids']}")
    print(f"missing_fields = {result['missing_fields']}")
    print(f"incomplete_invoice_ids = {result['incomplete_invoice_ids']}")

if __name__ == "__main__":
    main()
