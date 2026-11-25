#!/usr/bin/env python3
import csv
import json
import os
from decimal import Decimal, ROUND_HALF_UP

INPUT_CSV = "./inputs/invoices.csv"
OUTPUT_DIR = "outputs"
RECONCILED_CSV = os.path.join(OUTPUT_DIR, "reconciled.csv")
RECONCILIATION_JSON = os.path.join(OUTPUT_DIR, "reconciliation.json")


def main():
    # Ensure output directory exists
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Read raw file and strip line number prefixes like "1|"
    with open(INPUT_CSV, encoding="utf-8") as f:
        raw_lines = f.read().splitlines()
    cleaned_lines = []
    for line in raw_lines:
        # split at first pipe and keep remainder
        if "|" in line:
            _, rest = line.split("|", 1)
            cleaned_lines.append(rest)
        else:
            cleaned_lines.append(line)
    # Use csv module on cleaned lines
    reader = csv.DictReader(cleaned_lines)
    rows = list(reader)
    header = reader.fieldnames

    unique_rows = []
    seen_ids = set()
    duplicate_invoice_ids = []
    missing_fields = []
    incomplete_invoice_ids = []
    total_due = Decimal("0")

    for row in rows:
        invoice_id = row.get("invoice_id", "")
        if invoice_id in seen_ids:
            duplicate_invoice_ids.append(invoice_id)
            continue
        seen_ids.add(invoice_id)

        # Detect missing fields
        blank_cols = [col for col, val in row.items() if val.strip() == ""]
        if blank_cols:
            missing_fields.append({"invoice_id": invoice_id, "fields": blank_cols})

        qty = row.get("quantity", "").strip()
        unit = row.get("unit_price", "").strip()
        if qty == "" or unit == "":
            line_total = ""
            incomplete_invoice_ids.append(invoice_id)
        else:
            try:
                qty_dec = Decimal(qty)
                unit_dec = Decimal(unit)
                line_total = (qty_dec * unit_dec).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                total_due += line_total
                line_total = str(line_total)
            except Exception:
                line_total = ""
                incomplete_invoice_ids.append(invoice_id)
        # add line_total field
        row["line_total"] = line_total
        unique_rows.append(row)

    # Write reconciled CSV
    with open(RECONCILED_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header + ["line_total"])
        writer.writeheader()
        writer.writerows(unique_rows)

    # Build JSON report
    report = {
        "unique_invoice_count": len(unique_rows),
        "total_due": str(total_due.quantize(Decimal("0.01"))),
        "duplicate_invoice_ids": duplicate_invoice_ids,
        "missing_fields": missing_fields,
        "incomplete_invoice_ids": incomplete_invoice_ids,
    }
    with open(RECONCILIATION_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    main()
