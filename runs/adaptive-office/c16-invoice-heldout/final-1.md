All done. Here's the summary:

## Status: Complete

### Skill used
The `xlsx` skill was loaded (it covers CSV processing). No other skill was needed — this is a CSV reconciliation task with no action-item extraction or document processing involved.

### Output paths
- **`outputs/reconciled.csv`** — 5 rows, 7 columns (input columns + `line_total`)
- **`outputs/reconciliation.json`** — summary with all required fields
- **`outputs/evidence.json`** — checks with commands and observed results

### Checks executed and outcomes
| Check | Command | Observed | Result |
|-------|---------|----------|--------|
| Input row count & fields | `csv.DictReader` on `inputs/invoices.csv` | 6 rows, fields=[invoice_id,vendor,issued,due,quantity,unit_price] | **PASS** |
| Output row count & fields | `csv.DictReader` on `outputs/reconciled.csv` | 5 rows, fields=[...,line_total] | **PASS** |
| JSON content | `json.load` on `outputs/reconciliation.json` | unique_invoice_count=5, total_due="18.67", duplicate_invoice_ids=["J-202"], missing_fields=[{invoice_id:J-203,fields:[quantity]}], incomplete_invoice_ids=["J-203"] | **PASS** |
| Total arithmetic | Sum line_total column with Decimal | 18.67 | **PASS** |
| Independent per-line verification | Decimal ROUND_HALF_UP on each row | J-201=1.01, J-202=20.01, J-203=blank, J-204=-2.35, J-205=0.00 → total 18.67 | **PASS** |
| File hashes computed | `sha256sum` on all 4 files | Hashes recorded in evidence.json | **PASS** |

### Missing information / remaining problems
- **J-203** has a missing `quantity` field — `line_total` is left blank and the invoice is excluded from `total_due`. This is correctly flagged in `missing_fields` and `incomplete_invoice_ids`.
- No other missing fields or incomplete invoices exist in the input.
- The input file has 6 rows but only 5 unique invoice IDs — J-202 is a duplicate (appears twice with identical data). It is correctly listed in `duplicate_invoice_ids` and only one row is written to the output.