# MiniCPM5-15B paired text follow-up

Both harnesses used MiniCPM5-15B on the same synthetic inputs and independent grader.
Only one model case was active at a time.

| Case | Hermes | OpenBot |
|---|---|---|
| Archived invoice, original wording | Fail | Pass |
| Archived invoice, one clarification | Pass | Pass |
| Fresh invoice, one clarification | Pass | Fail |
| Text packet with corrections and missing fields | Pass | Pass |
| Code and failing log diagnosis | Pass | Correct answer; strict transport fail |
| Sol repair with independent regression checks | Pass | Pass |
| Three fresh sessions, durable Kanban handoff | 3/7 | 4/7 |

## Evidence

- Archived invoice, original wording. [hermes](office-baseline/hermes/grade.json) · [openbot](office-baseline/openbot/grade.json)
- Archived invoice, one clarification. [hermes](office-clarified/hermes/grade.json) · [openbot](office-clarified/openbot/grade.json)
- Fresh invoice, one clarification. [hermes](office-transfer/hermes/grade.json) · [openbot](office-transfer/openbot/grade.json)
- Text packet with corrections and missing fields. [hermes](packet/hermes/grade.json) · [openbot](packet/openbot/grade.json)
- Code and failing log diagnosis. [hermes](diagnosis/hermes/grade.json) · [openbot](diagnosis/openbot/grade.json)
- Sol repair with independent regression checks. [hermes](regression/hermes/grade.json) · [openbot](regression/openbot/grade.json)
- Three fresh sessions, durable Kanban handoff. [hermes](handoff/hermes/summary.json) · [openbot](handoff/openbot/summary.json)
- OpenBot emitted the requested -1.0. Its tool transport passed -1 to the strict grader. The code fix and numeric answer were correct. [Wire review](diagnosis/transport-review.json)

[Protocol and scoring](PROTOCOL.md)
