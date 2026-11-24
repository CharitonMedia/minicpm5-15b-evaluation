## Status: Complete

**Skill used:** `xlsx` — loaded and followed. Its catalog explicitly includes CSV processing, and the task requires CSV input/output with arithmetic, which fits.

## Output paths

- `outputs/reconciled.csv` — 4 unique invoice rows with line_total column
- `outputs/reconciliation.json` — summary metrics
- `outputs/evidence.json` — check records with actual command observations

## Checks actually executed and outcomes

| Check | Outcome |
|---|---|
| Read input `inputs/invoices.csv` (5 data rows, 6 lines) | ✅ Passed — identified INV-103 duplicate, INV-104 blank `due` |
| Run reconciliation script (Decimal + ROUND_HALF_UP) | ✅ Passed — computed line_totals and total_due |
| Read back `outputs/reconciled.csv` | ✅ Passed — 4 rows, all original fields + line_total, blanks preserved |
| Read back `outputs/reconciliation.json` | ✅ Passed — all 5 fields present with correct types |
| Verify unique_invoice_count=4 | ✅ Passed — matches row count and unique IDs |
| Verify total_due="371.75" | ✅ Passed — recomputed sum matches |
| Verify duplicate_invoice_ids=["INV-103"] | ✅ Passed — matches input duplicate detection |
| Verify missing_fields=[{INV-104,["due"]}] | ✅ Passed — matches blank field detection |
| Verify incomplete_invoice_ids=[] | ✅ Passed — no missing quantity/unit_price in input |
| Verify line_totals with Decimal ROUND_HALF_UP | ✅ Passed — INV-101=59.85, INV-102=251.00, INV-103=48.00, INV-104=12.90 |
| Verify original field values preserved including blanks | ✅ Passed |
| sha256sum file hashes | ✅ Recorded in evidence.json |

## Missing information or remaining problems

None. All checks passed on the first cycle. Source file `inputs/invoices.csv` was not modified.