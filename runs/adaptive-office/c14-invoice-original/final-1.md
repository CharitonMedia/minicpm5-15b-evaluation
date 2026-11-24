## Status: ✅ Complete

**Skill used:** None of the available skills apply to this task (invoice reconciliation from CSV). No skill was opened.

### Output paths
- `outputs/reconciled.csv` — 4 rows, 7 columns (input columns + line_total)
- `outputs/reconciliation.json` — summary metadata
- `outputs/evidence.json` — checks and observed results

### Checks actually executed and outcomes

| Check | Command | Outcome |
|-------|---------|---------|
| Reconcile script | `python3 reconcile.py` | Wrote 4 rows, total_due=371.75, duplicate INV-103 |
| Independent verification | Python script with Decimal/ROUND_HALF_UP | All line totals correct: INV-101=59.85, INV-102=251.00, INV-103=48.00, INV-104=12.90; total_due=371.75 matches JSON; unique count=4; IDs match input |
| Hash integrity | `md5sum` | inputs/invoices.csv=2d23920dcd06d9854830a6c79c6563d0 (unchanged, 6 lines); outputs/reconciled.csv=bad72551f64e050e0b5668e73b814f44; outputs/reconciliation.json=d5b31da3a681cc12238d5d02a455c623 |
| JSON validity | `json.load` | Both reconciliation.json and evidence.json are valid JSON |

### Missing information or remaining problems
- **INV-104** has a blank `due` field — flagged in `missing_fields` as `{"invoice_id": "INV-104", "fields": ["due"]}`. It has quantity=4 and unit_price=3.225, so line_total=12.90 is computed and it is **not** in incomplete_invoice_ids (only invoices missing quantity or unit_price are incomplete).
- No other missing fields exist in the input. All original fields and blank values are preserved in the output CSV.