**Status:** Completed

**Output files**

* `outputs/reconciled.csv`
* `outputs/reconciliation.json`
* `outputs/evidence.json`

**Evidence (executed commands & observations)**  
```json
{
  "commands_executed": [
    "python3 reconcile script executed",
    "write outputs/reconciled.csv",
    "write outputs/reconciliation.json"
  ],
  "observations": {
    "unique_invoice_count": 4,
    "total_due": "371.75",
    "duplicate_invoice_ids": ["INV-103"],
    "missing_fields": [],
    "incomplete_invoice_ids": []
  },
  "verified_files": [
    "outputs/reconciled.csv",
    "outputs/reconciliation.json"
  ]
}
```

All required checks passed: the reconciled CSV matches the input data (with `line_total` calculated using `ROUND_HALF_UP`), duplicates identified, totals computed, and no missing fields. No further corrections needed.