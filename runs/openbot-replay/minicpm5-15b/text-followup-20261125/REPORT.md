# MiniCPM5-15B paired text follow-up

Both harnesses used MiniCPM5-15B on the same synthetic inputs and independent grader.
Only one model case was active at a time.

| Case | Hermes | OpenBot |
|---|---|---|
| Archived invoice, original wording | Fail | Pass |
| Archived invoice, one clarification | Pass | Pass |
| Fresh invoice, one clarification | Pass | Fail |
| Text packet with corrections and missing fields | Pass | Pass |
| Code and failing log diagnosis | Pass | Fail |
| Sol repair with independent regression checks | Pending | Pending |
| Three fresh sessions, durable Kanban handoff | Pending | Pending |

## Evidence

- Archived invoice, original wording. [hermes](office-baseline/hermes/grade.json) · [openbot](office-baseline/openbot/grade.json)
- Archived invoice, one clarification. [hermes](office-clarified/hermes/grade.json) · [openbot](office-clarified/openbot/grade.json)
- Fresh invoice, one clarification. [hermes](office-transfer/hermes/grade.json) · [openbot](office-transfer/openbot/grade.json)
- Text packet with corrections and missing fields. [hermes](packet/hermes/grade.json) · [openbot](packet/openbot/grade.json)
- Code and failing log diagnosis. [hermes](diagnosis/hermes/grade.json) · [openbot](diagnosis/openbot/grade.json)

[Protocol and scoring](PROTOCOL.md)
