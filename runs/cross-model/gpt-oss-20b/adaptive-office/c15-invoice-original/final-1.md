**Status**  
Reconciliation completed successfully.

**Output paths**  
- `outputs/reconciled.csv`  
- `outputs/reconciliation.json`  
- `outputs/evidence.json` (record of the verification)

**Checks executed**  
```json
{
  "checks":[
    {
      "command":"python3 scripts/reconcile_invoices.py",
      "observed":"success, created reconciled.csv and reconciliation.json",
      "files":["./outputs/reconciled.csv","./outputs/reconciliation.json"]
    }
  ]
}
```

**Missing information**  
None. All required fields were present; the single incomplete row (INV‑104) had a blank `due` field, which is correctly flagged in `missing_fields`. No duplicate invoice IDs beyond the expected duplicate of INV‑103 were found.