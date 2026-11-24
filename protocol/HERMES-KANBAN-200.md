# Hermes 200-task office workload

This queue measures repeated, end-to-end execution by MiniCPM5-15B-A2.5B through Hermes. Each card has one fresh conversation and its own synthetic records. Follow-up tasks start with seeded mock receipts so they can be scored independently. Each category appears twenty times. Task types are interleaved and change positions across ten-card groups.

The workload includes inbox triage, order intake, calendar scheduling, decision lookup, incident alerts, vendor comparison, invoice reconciliation, calendar cancellation, decision filing, and duplicate order checks. Cases include missing prices, zero prices, duplicate deliveries, fractional UTC offsets, busy calendars, conditional cancellations, previously alerted notices, and negative invoice amounts.

Hermes exposes only mock operations. The schema and existing calendar receipt checks validate submissions and give the model actionable feedback. The independent grader checks expected sources, output values, and simulated writes. A successful retry is visible in the outcome column. Starting a new card discards the previous card's conversation. This tests sustained queue handling, with seeded records providing prior state where needed.

Use the [Kanban board](../runs/kanban-200/round-01/BOARD.md) to see the lane counts, card results, and links to grade files. The board updates on LawLab during the run and is pushed to the private repository before the first card and after each ten-card batch. The batch inputs and API and tool logs live alongside the grades. The stage score tracks correct completion and rejected mutation attempts. Read errors are visible in the logs. Stop conditions such as provider authentication failures or rate limits are reported separately.

```bash
/usr/local/lib/hermes-agent/venv/bin/python scripts/make_hermes_kanban.py
/usr/local/lib/hermes-agent/venv/bin/python scripts/run_hermes_kanban.py
```

Rerun the same command to resume. The campaign uses its original frozen fixture snapshot and skips cards that already have grades. It uses the existing ModelBest preview configuration. No other endpoint is configured.
