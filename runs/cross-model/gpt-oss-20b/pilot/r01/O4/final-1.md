Created `outputs/reconciled.csv` and `outputs/reconciliation.json` from `inputs/invoices.csv`.  
- `reconciled.csv` contains one row per unique invoice with `line_total` rounded half‑up to cents.  
- `reconciliation.json` reports: 4 unique invoices, total due `371.75`, duplicate ID `INV‑103`, and missing field `due`.