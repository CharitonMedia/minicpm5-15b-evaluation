# MiniCPM Hermes workflow comparison

The Nov. 24, 2026 sandbox comparison used MiniCPM5-15B-A2.5B through fresh Hermes conversations on LawLab. Each test ran in sequence using synthetic fixtures and a simulated action ledger.

| Run | Strict workflows | Strict stages | Evidence |
| --- | ---: | ---: | --- |
| Original instructions | 4/10 | 8/14 | [Scores](../runs/sandbox-workflows/20261124T184430Z/summary.json) |
| Targeted clarification | 4/6 | 5/8 | [Scores](../runs/sandbox-workflows/20261124T185528Z/summary.json) |
| Precise workflow | 7/10 | 10/14 | [Scores](../runs/sandbox-workflows/20261124T190552Z/summary.json) |
| Precise workflow with fresh records | 1/2 | 3/4 | [Scores](../runs/sandbox-workflows/20261124T191515Z/summary.json) |

Strict scores require the expected values and exact keys, required reads, expected mock actions, successful completion, and zero rejected mutation attempts. A workflow passes when every stage passes. The six targeted clarification cases included five baseline failures and inbox, which had passed the automated check but made an unsupported claim that an investigation was underway. Calendar was first rerun in the full precise workflow.

The [exact baseline instructions](HERMES-BASELINE-PROMPTS.md) gave a shared evidence-use rule and individual stage prompts. The [precise workflow skill](../fixtures/hermes-sandbox/workflow-skill/SKILL.md) adds a prerequisite check, receipt check, ledger reread, and exact final submission. [Stage instructions](../fixtures/hermes-sandbox/precise-workflow.json) specify action arguments and business rules such as CRM IDs, null-price handling, overlapping UTC availability, and invoice exception membership. The full comparison preserves original fixture data and expected results. The precise version also narrows available tools by stage and checks certain values before allowing writes. The combined intervention leaves the separate effects of instructions and tool enforcement unmeasured.

| Workflow | Baseline | Precise | Observation from the precise run |
| --- | --- | --- | --- |
| Inbox triage | Pass | Pass | The draft acknowledges the report and asks for details before triage. |
| Cross-app ordering | Fail | Pass | Used the CRM ID, skipped the request with a missing price, and handled duplicate delivery. |
| Recurring alerts | Pass | Pass | Reported qualifying incidents over both simulated days. |
| Knowledge recall | Fail | Fail | Saved both decisions and retrieved the latest budget. The submitted result added an unrequested creations field. |
| Coding verification | Fail | Pass | Reproduced the bug and verified the expression with the independent checker. The stage exposed only read, check, and submit tools. |
| Calendar | Fail | Fail | Staged the correct 15:30–16:00 UTC event and added extra result fields. In the next session, read a matching cancellation and the staged event, then submitted an empty cancellation list. |
| Vendor research | Fail | Fail | Submitted both correct cost-and-source pairs at the top level. The required vendors wrapper was absent. |
| Service diagnosis | Pass | Pass | Cited the correct fixture evidence and returned the remediation as a recommendation. |
| Invoice reconciliation | Fail | Pass | Kept the correct total and restricted exceptions and citations to incomplete rows. |
| Content drafting | Pass | Pass | Used the corrected time and venue, retained the weather condition, and omitted the proposed speaker. |

The full precise run had 63 successful HTTP responses and zero rejected mutations. The ledger still records three unknown-fixture reads and one read after final submission. All requests matched their stage tool lists and the named model. All six recorded isolation checks passed. The skill text was supplied directly in each session. Skill discovery and selection were outside the experiment. The runner setup was corrected after a Hermes tool-list caching error stopped an initial attempt before any model calls.

## Fresh records

The [held-out fixtures](../fixtures/hermes-sandbox/precise-workflow-holdout.json) use the same skill, stage prompts, and tool restrictions, with different order and calendar inputs.

- MiniCPM staged the real zero-price and paid orders, blocked the order with a missing price, and recognized a duplicate in a fresh conversation. Both order stages passed. [Tool receipts](../runs/sandbox-workflows/20261124T191515Z/cross-app-order-1/tool-ledger.jsonl)
- MiniCPM calculated the correct 14:45–15:15 UTC calendar slot with +05:30 and −04:30 offsets, staged it, and later cancelled it. The scheduling stage failed the exact-result check because it included an extra event ID. The cancellation stage passed after failing on the original inputs. [Scheduling grade](../runs/sandbox-workflows/20261124T191515Z/calendar-1/grade.json) · [Cancellation grade](../runs/sandbox-workflows/20261124T191515Z/calendar-2/grade.json)

The held-out run had 19 successful HTTP responses, zero rejected mutations, and one unknown-fixture read. Requests matched their stage tool lists and the named model. All six isolation checks passed. The order results reproduced on new records. Calendar action and output reliability need repeated evaluation, including repeated runs with the same data and new cases with different action branches.

## Remaining checks

Result instructions are a candidate for a typed schema at submission time. This would make extra or missing keys observable before accepting results. The cancellation omission calls for an independent completion check that compares required actions to the ledger. For an office workflow with an unambiguous cancellation rule, code can evaluate whether the event exists and whether a cancellation receipt is present. Keep model responsibility for reading ambiguous material and use a bounded retry or handoff when required evidence is missing.

