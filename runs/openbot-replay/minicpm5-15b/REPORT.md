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
| linked-kanban-original | Matched timeout replay queued | 1/7 |
| linked-kanban-clarified | 3/7 | 3/7 |

## 200-card board

170/200 cards paired. On these cards OpenBot passed 115 and Hermes passed 154.

| OpenBot outcome | Count |
|---|---:|
| first pass | 103 |
| recovered | 12 |
| accepted failed grading | 53 |
| unresolved | 2 |

## Office and supervision

| Group | OpenBot paired passes | Hermes on the same runs |
|---|---:|---:|
| office | Pending | Pending |
| supervision | Pending | Pending |

## Odyssey

- odyssey-one-shot is queued.
- odyssey-repair is queued.
