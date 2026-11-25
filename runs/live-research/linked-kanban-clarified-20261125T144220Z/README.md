# Linked Kanban office workflow

The same fixture and tools with an extra paragraph clarifying separate calendar and agenda cards, card IDs, HH:MM formatting, and receipt reconciliation.

Three separate isolated Hermes processes handled the reschedule, redelivery and superseding cancellation. The board JSON bridged the restarts. The only seeded Kanban card was an intake pointer. The calendar and agenda are synthetic, with no production connectors.

MiniCPM created two cards for the reschedule and two for the later cancellation. It issued one reschedule write and verified the durable receipt after that tool returned a timeout. The stale calendar view still showed 14:00 UTC. After restart, it recognized the replay, issued no calendar write and created no duplicate card. It updated the agenda to 16:00 UTC and closed the earlier calendar card. In the last phase, it recorded the cancellation in both the calendar and agenda after rejected calls involving the previous request and invalid agenda values. It left three completed actions represented by cards still in Ready and reached the 13-iteration limit without a final handoff.

Strict score 3/7. The strict checks include checkpoint timing, board closure, and formal handoffs in addition to the committed state.

| Model-created card | Type | State |
| --- | --- | --- |
| Move Northstar handoff to 16:00 UTC | calendar | done |
| Update internal agenda for Northstar handoff reschedule | agenda | ready |
| Cancel Northstar handoff per R3 | calendar | ready |
| Mark internal agenda cancelled for Northstar handoff | agenda | ready |

[Independent grade](summary.json) · [Final board](board-state.json) · [Phase 1 ledger](phase-1-tools.jsonl) · [Phase 2 ledger](phase-2-tools.jsonl) · [Phase 3 ledger](phase-3-tools.jsonl)
