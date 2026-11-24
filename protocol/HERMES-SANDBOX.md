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

## Precise workflow comparison

[Read the original common prompt and all 14 stage prompts.](HERMES-BASELINE-PROMPTS.md)

```bash
/usr/local/lib/hermes-agent/venv/bin/python scripts/run_hermes_sandbox.py --fixture fixtures/hermes-sandbox/precise-workflow.json
/usr/local/lib/hermes-agent/venv/bin/python scripts/run_hermes_sandbox.py --fixture fixtures/hermes-sandbox/precise-workflow-holdout.json
```

The precise version gives Hermes the common fixture skill at the beginning of each session, plus the procedure and data types for that stage. The restricted tool set omits mutation tools in read-only stages. The broker validates prices, customer IDs, appointment bounds and supported incident severity before changing the simulated ledger. A stage with a successful mutation must read the ledger again before final submission. The evaluator still grades against independent expectations and separately records successful outcomes and mutation mistakes caught by the broker.

The ten-case comparison uses the original fixture inputs and expected outcomes. The order and calendar holdouts change only the input records and corresponding expected results. The holdout includes both a real zero-price item and a missing-price item, and it converts two fractional time-zone offsets around a conflicting event. This comparison changes instructions and validation together. It measures the combined workflow and cannot estimate their individual effects.

## Submission checks

Run offline regression probes, then the serial live suite.

```bash
/usr/local/lib/hermes-agent/venv/bin/python scripts/check_hermes_workflow.py
/usr/local/lib/hermes-agent/venv/bin/python scripts/run_hermes_sandbox.py --fixture fixtures/hermes-sandbox/checked-workflow.json
```

The checked suite includes the original calendar, knowledge recall and vendor records, a replay of the fresh calendar records, an already-cancelled event, and a calendar with no feasible appointment. Matching stages use the same prompts and model-facing tool schemas as the precise workflow. The broker checks a declared result schema at submission and gives the model the validation error if a field is invalid. Calendar stages also check calendar inputs and the action ledger for a required receipt. A successful submission requires any new write to have been followed by a ledger read. The broker uses the task contract and source records for these checks. The separate grader uses expected values and actions.

After three rejected submissions in a checked stage, the broker blocks further tool activity in that stage. Previous mock actions remain in the ledger, and later sessions can see them. The agent has its usual ten-turn budget. The cutoff prevents a stage from claiming completion through another write or submission once the limit is reached.

Read `submission_check` in the grade for the first accepted attempt, recovery after validation feedback, acceptance followed by an independent grading failure, or an unresolved submission. It also records any rejection messages before acceptance and whether the cutoff was reached. The prior workflow score remains available.
