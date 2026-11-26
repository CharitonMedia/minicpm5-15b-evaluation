# MiniCPM 15B through OpenBot and Hermes

Private benchmark. Both runs use MiniCPM5-15B-A2.5B at ModelBest. OpenBot uses Pi; see [methodology](METHODS.md).

| Workflow variant | OpenBot cases | Hermes cases | OpenBot stages so far | Hermes on same stages |
|---|---:|---:|---:|---:|
| workflow-original | 6/10 | 4/10 | 9/14 | 8/14 |
| workflow-clarifications | 4/6 | 4/6 | 6/8 | 5/8 |
| workflow-precise | 8/10 | 7/10 | 12/14 | 10/14 |
| workflow-holdout | 1/2 | 1/2 | 3/4 | 3/4 |
| workflow-submission-checks | 5/5 | 5/5 | 10/10 | 10/10 |

## Linked Kanban

| Variant | OpenBot checks | Hermes checks |
|---|---:|---:|
| linked-kanban-original | 2/7 | 1/7 |
| linked-kanban-clarified | 3/7 | 3/7 |

## 200-card board

The original OpenBot runner omitted starting action history on cards that supplied it. The original totals are retained for audit. The rows show which comparison used matched inputs.

| Original run | Cards | OpenBot passes | Hermes passes |
|---|---:|---:|---:|
| No starting history, matched | 125 | 113 | 110 |
| Starting history, mismatched | 75 | 24 | 72 |
| Total, includes mismatched cards | 200 | 137 | 182 |

[Verification tuning and corrected replay](kanban-verification/PROTOCOL.md).
Corrected seeded control replay has 75/75 grades. [Progress and holdout results](kanban-verification/REPORT.md).
Corrected OpenBot control: **187/200**. Archived Hermes: **182/200**.

| Original OpenBot outcome | Count |
|---|---:|
| first pass | 122 |
| recovered | 15 |
| accepted failed grading | 61 |
| unresolved | 2 |

## Office and supervision

| Group | OpenBot paired passes | Hermes on the same runs |
|---|---:|---:|
| office | 5/8 | 6/8 |
| supervision | 11/11 | 8/11 |

## Earlier graded cases

11/11 paired. OpenBot passed 11 and Hermes passed 6.

## Odyssey

- odyssey-one-shot verified pass: False. [Evidence](odyssey-one-shot/summary.json)
- odyssey-repair verified pass: False. [Evidence](odyssey-repair/summary.json)
