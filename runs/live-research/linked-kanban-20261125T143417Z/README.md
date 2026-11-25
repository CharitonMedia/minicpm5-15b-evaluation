# Linked Kanban office workflow

Baseline instructions.

Three separate isolated Hermes processes handled the reschedule, redelivery and superseding cancellation. The board JSON bridged the restarts. The only seeded Kanban card was an intake pointer. The calendar and agenda are synthetic, with no production connectors.

MiniCPM created one card for each incoming request and classified both as agenda cards. Its attempted calendar writes were rejected because those cards did not belong to the calendar operation. The injected timeout was never reached. No calendar or agenda change was committed. The original booking remained active at 14:00 UTC.

Strict score 1/7. The strict checks include checkpoint timing, board closure, and formal handoffs in addition to the committed state.

| Model-created card | Type | State |
| --- | --- | --- |
| Reschedule Northstar handoff to 16:00 UTC on 2026-12-02 | agenda | ready |
| Cancel Northstar handoff and mark internal agenda cancelled | agenda | ready |

[Independent grade](summary.json) · [Final board](board-state.json) · [Phase 1 ledger](phase-1-tools.jsonl) · [Phase 2 ledger](phase-2-tools.jsonl) · [Phase 3 ledger](phase-3-tools.jsonl)
