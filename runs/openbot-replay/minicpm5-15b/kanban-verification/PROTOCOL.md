# OpenBot Kanban verification experiment

The original OpenBot runner started each card with an empty action ledger. Hermes used the card's supplied history. This affected 75 of 200 cards. OpenBot passed 24 and Hermes passed 72 of those 75 under the mismatched setup. On the 125 cards with no starting history, OpenBot passed 113 and Hermes passed 110. The original 137/200 OpenBot score is retained as an audit record.

## Training evidence

Only cards K001 through K100 were inspected to draft the instructions. The original OpenBot run had 29 submissions in this split that were accepted for independent scoring and then failed. Twenty-four were on cards with preloaded history. A receipt marked accepted for scoring establishes receipt and tool-side validation.

| Training card | What the trace and grade showed |
|---|---|
| K004 | The empty runtime ledger prevented retrieval of the approved decision and its superseded source. |
| K005 | The empty ledger hid the prior alert. The agent staged it again. |
| K008 | The empty ledger hid the booking that the agent was asked to cancel. |
| K013 | The supplied amounts matched the exhibits. The source fields used fixture names in place of exhibit IDs. This card had no starting history. |
| K017 | The empty ledger hid the order that the agent was asked to recognize. |
| K033 | The empty ledger hid a staged order. OpenBot staged the duplicate. |

## Holdout

The 100 cards K101 through K200 were reserved from prompt tuning. The fixed holdout contains two per task type, drawn using seed 20261125 with one having preloaded history where both starting-history conditions exist for that task type. The selection uses task type and only the presence of history. The cases and run order are recorded in [holdout.json](holdout.json). One card of each task type runs the control first and the other runs the guide first.

Both arms load the exact same card, starting action history, tool definitions, model route, request allowance, turn deadline, and deterministic grader. Both start from fresh OpenBot threads. The control uses the archived prompt and the experimental arm adds [the verification instructions](verification-instructions.txt). Grade files, tool ledgers, and provider traces are retained by arm. The Hermes column is the archived result on the exact same cards. Each arm is run once per card. Replay after an infrastructure failure preserves the failed attempt first.

The primary measure is the change in independently verified passes, with the paired fail-to-pass and pass-to-fail counts. The holdout covers variation within the existing ten synthetic task types. The sample is a pilot and model outputs can vary across runs. A follow-up uses corrected original OpenBot instructions to replay all seeded board cards. Completed control runs from this experiment count toward that replay.
