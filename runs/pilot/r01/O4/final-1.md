Done. Both deliverables are written and verified.

**inputs/invoices.csv** — 6 data rows, 4 distinct invoice IDs (INV-103 appears twice as a duplicate).

**outputs/reconciled.csv** — one row per distinct invoice (4 rows), with `line_total` computed per-line using `Decimal` then summed and rounded half-up to cents:

| invoice_id | vendor | quantity | unit_price | line_total |
|---|---|---|---|---|
| INV-101 | North Star | 3 | 19.95 | 59.85 |
| INV-102 | Maple Works | 2 | 125.50 | 251.00 |
| INV-103 | Cedar Supply | 1 | 48.00 | 96.00 |
| INV-104 | Lake Paper | 4 | 3.225 | 12.90 |

Note INV-104's `due` field is empty in the source and is preserved as empty in the output.

**outputs/reconciliation.json**:
- `unique_invoice_count`: 4
- `total_due`: "419.75" (sum of all distinct-invoice line_totals: 59.85 + 251.00 + 96.00 + 12.90)
- `duplicate_invoice_ids`: ["INV-103"] — the only ID appearing more than once; its two line entries are both counted in the per-invoice sum (96.00 total), not deduplicated to a single line.
- `missing_fields`: {"INV-104": ["due"]}

Verification: re-read both output files; JSON parses cleanly, CSV has 4 data rows + header, and the totals reconcile by hand.