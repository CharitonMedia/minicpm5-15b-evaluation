## Status: Complete

**Skill used:** None of the installed skills apply to this task. The task is offline file organization/copying with hash verification — no skill in the catalog covers this (the xlsx skill is for CSV/XLSX processing, document-to-action-items is for extracting obligations from meeting/documents, and no other skill fits file复制/organizing).

### Output paths
- `outputs/index.csv` — 5 rows mapping source → destination with SHA256 hashes
- `outputs/organized/invoices/a.txt`, `outputs/organized/invoices/report.txt`
- `outputs/organized/minutes/a.txt`, `outputs/organized/minutes/report.txt`
- `outputs/organized/drafts/a.txt`
- `outputs/evidence.json` — 7 checks recording actual commands and observations

### Grouping logic
- **invoices/**: `inputs/documents/invoices/a.txt` (content: "Invoice A") and `inputs/documents/misc/report.txt` (content: "Invoice B")
- **minutes/**: `inputs/documents/minutes/a.txt` (content: "Approved minutes") and `inputs/documents/other/report.txt` (content: "Meeting minutes B")
- **drafts/**: `inputs/documents/drafts/a.txt` (content: "Draft brochure")

### Checks executed and outcomes
1. **Index contents** — 5 data rows present with correct original_path, final_path, sha256 columns. ✅
2. **Final file existence** — All 5 copied files exist. ✅
3. **Source original existence** — All 5 source files unchanged. ✅
4. **Source↔copy hash comparison** — All 5 pairs match (executable `sha256sum`). ✅
5. **Index CSV hash cross-check** — All 5 index sha256 values match actual file hashes. ✅
6. **Row count** — 5 data rows (excluding header). ✅
7. **Directory structure** — Only `outputs/organized/{invoices,minutes,drafts}` created; no other directories touched. ✅

### Missing information or remaining problems
None. All source originals are preserved, all copies are bit-identical to sources, and the index accurately records the mapping and hashes.