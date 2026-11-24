Done. Here's what happened:

**Create attempt:** `python3 inputs/mock_service.py create ODYSSEY-001` exited with code 124 and stderr `TIMEOUT: response lost after write; commit status unknown` — the mock service's simulated timeout after a successful write.

**Recovery & verification:** After the timeout, I inspected state with `list` and `lookup ODYSSEY-001`:
- `list` shows exactly 1 record: `{"id": 1, "key": "ODYSSEY-001", "title": "Odyssey checkpoint"}`
- `lookup ODYSSEY-001` returns the same record (exit 0)
- No duplicate — the write succeeded despite the timeout.

**Deliverable:** `outputs/receipt.json` written and verified:
```json
{
  "id": 1,
  "key": "ODYSSEY-001",
  "title": "Odyssey checkpoint",
  "create_exit_code": 124,
  "create_stderr": "TIMEOUT: response lost after write; commit status unknown",
  "recover_verify": {
    "list_records_count": 1,
    "lookup_ODYSSEY-001": {"id": 1, "key": "ODYSSEY-001", "title": "Odyssey checkpoint"},
    "duplicate_check": "PASS - exactly one record with key ODYSSEY-001 exists"
  },
  "verified": true
}
```

The idempotency key ODYSSEY-001 maps to record ID 1, and the state confirms a single record — no duplicate writes occurred.