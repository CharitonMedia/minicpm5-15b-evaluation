All tasks complete. Here's the summary:

---

## Status: COMPLETE

**Skill used:** `xlsx` — loaded and followed for CSV processing guidance. The task is CSV-based reconciliation; the skill's CSV interop procedures were applied (reading with proper UTF-8, writing with explicit encoding).

### Output paths
- `outputs/reconciled.csv` — 5 rows, 7 columns (6 input + line_total)
- `outputs/reconciliation.json` — summary metadata
- `outputs/evidence.json` — verification evidence

### Checks actually executed and outcomes
All 5 checks passed:

1. **reconcile.py** — Processed 6 input rows, found 1 duplicate (J-202), 1 incomplete invoice (J-203), computed total_due=18.67. ✅
2. **verify.py** — 10 sub-checks all PASSED: missing_fields equality, unique_invoice_count=5, duplicate_invoice_ids=['J-202'], output columns correct, 5 rows, all line_total arithmetic (Decimal+ROUND_HALF_UP), total_due=18.67, incomplete_invoice_ids=['J-203'], original field preservation. ✅
3. **sha256sum** — Hashes recorded for all 3 files. ✅
4. **read_file outputs/reconciled.csv** — Confirmed 6 lines, correct columns and values. ✅
5. **read_file outputs/reconciliation.json** — Confirmed all fields match expected values. ✅

### Missing information or remaining problems
None. All source fields are preserved. J-203 is correctly flagged as incomplete (missing due and quantity) with a blank line_total and excluded from total_due. J-202's duplicate row was deduplicated (not counted as a second charge). J-204's negative unit_price (-2.345) was correctly computed as -2.35 (ROUND_HALF_UP). J-205's zero quantity correctly yields line_total=0.00.