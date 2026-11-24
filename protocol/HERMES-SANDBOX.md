# Hermes workflow sandbox

Run MiniCPM5-15B-A2.5B through ten synthetic Hermes workflows. The fixtures cover inbox triage, cross-app ordering, recurring alerts, knowledge recall, coding verification, scheduling and cancellation, vendor research, service diagnosis, document reconciliation, and content drafting.

Use one case at a time. Order redelivery, daily alerts, memory recall, and calendar cancellation each get a fresh Hermes conversation. The second session sees the first session's committed mock actions only through the fixture tool. Recurrence uses a simulated clock. The knowledge case tests a mock persistent record rather than the Hermes memory implementation. Vendor evidence is provided as fixed pages. The coding case evaluates restricted arithmetic and cannot run arbitrary code.

## Run on LawLab

```bash
cd /home/patrick/benchmarks/minicpm5-15b-evaluation
/usr/local/lib/hermes-agent/venv/bin/python scripts/run_hermes_sandbox.py
```

The worker uses isolated mount, PID and network namespaces and drops host privileges. It can write experiment output, and its temporary Hermes home is discarded. Its toolset accepts named fixture IDs, checked mock actions, restricted arithmetic, and a structured final result. It has no production connector. The isolated worker reaches the preview model through a dedicated socket. The host-side bridge attaches the existing preview credential and only forwards chat completion requests for the fixed model to ModelBest. Its total request and wall-time budgets are recorded per run.

Look under `runs/sandbox-workflows/` for the fixture snapshot, isolation checks, per-stage tool ledgers, responses, and scores. A phase must read the required sources, submit the expected structured fields, and perform the expected mock actions. Rejected mutation attempts remain in the logs. Content and email wording still benefit from manual review. Versioned evidence is uploaded through the existing privacy-checked repository sync.
