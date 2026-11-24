All checks pass. Here's the final report:

---

## Status: ✅ Complete

### Output paths
- `outputs/reconciled.csv` — 4 unique invoice rows with `line_total` column
- `outputs/reconciliation.json` — summary metadata
- `outputs/evidence.json` — check log and command observations

### Checks actually executed and outcomes
| Check | Result |
|---|---|
| CSV columns = input + `line_total` | PASS |
| CSV row count = unique invoice count (4) | PASS |
| INV-101 line_total=59.85 (3×19.95) | PASS |
| INV-102 line_total=251.00 (2×125.50) | PASS |
| INV-103 line_total=48.00 (1×48.00, duplicate collapsed) | PASS |
| INV-104 line_total=12.90 (4×3.225, ROUND_HALF_UP) | PASS |
| CSV line_totals sum = JSON total_due (371.75) | PASS |
| JSON unique_invoice_count=4 | PASS |
| JSON total_due="371.75" | PASS |
| JSON duplicate_invoice_ids=["INV-103"] | PASS |
| JSON missing_fields=[] | PASS |
| JSON incomplete_invoice_ids=[] | PASS |
| Source file unchanged (sha256 verified) | PASS |

**13 passed, 0 failed.**

### Missing information or remaining problems
- **INV-104 has a blank `due` date** — this is a missing field in the input, but the task only requires flagging missing `quantity` or `unit_price`. The `due` field is preserved as blank in the output. No other missing fields exist.
- No incomplete invoices (all rows have both `quantity` and `unit_price`).
- No blocked checks. All required source data was present.