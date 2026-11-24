# Hermes submission and receipt checks

This follow-up tests whether MiniCPM5-15B-A2.5B can recover when Hermes rejects a malformed result or a missing calendar action. It replays seven stages with their original synthetic inputs and adds three no-action stages. The live sessions ran one at a time on LawLab.

The validator receives the stage schema and the current ledger. The separate grader receives expected answer values. A calendar stage with an eligible appointment must record the event, and a matching cancellation request must produce a new cancellation receipt unless the event was already cancelled. The reported times and cancellation IDs must match the stage receipts. The schema checks result shape and types, including nested vendor fields.

The worker takes no further tool actions after three rejected submissions in a checked stage. This is a stage cutoff. Earlier mock actions are retained in the ledger for later sessions. The offline probe exercised a recovery after a missing receipt and forced the cutoff with three invalid submissions, then tried a write to confirm it was blocked.

The matched replay kept the previous prompts and model-facing tool schemas. Single replays can vary, so identify effects of the checks by inspecting the actual rejection and subsequent correction. Use the before-and-after scores to describe observed outcomes.

An initial sandbox preflight failed because its out-of-window test record omitted the required event ID. It forwarded zero model requests. The rerun included the event ID in that probe and checked schema declarations inside the sandbox before inference.

## Live outcomes

All five workflows and all ten stages passed. Eight stages passed on their first submission, and two passed after one rejection. The matched stages went from two passes in seven in the previous runs to seven in seven in this run. The three added no-action stages passed on their first submissions.

| Workflow | Passed stages | Evidence |
| --- | ---: | --- |
| Original calendar | 2/2 | Scheduled 15:30–16:00 UTC, then cancelled the event in a fresh session. |
| Knowledge recall | 2/2 | Saved the two decision records and recovered the current budget with exact fields. |
| Vendor research | 1/1 | Kept the correct vendor facts and citations and removed an unexpected created field after rejection. |
| Fresh calendar | 3/3 | Scheduled 14:45–15:15 UTC, corrected an omitted cancellation after rejection, and handled redelivery without another write. |
| Calendar with no slot | 2/2 | Returned null times and made no calendar changes across both sessions. |

- The vendor tool rejected an extraneous created field. MiniCPM preserved the nested vendor data and submitted again. [Vendor ledger](../runs/sandbox-workflows/20261124T204108Z/vendor-research-1/tool-ledger.jsonl)
- MiniCPM initially submitted an empty cancellation list for a pending cancellation. After rejection it called cancel_event, reread the ledger, and submitted the matching ID. [Cancellation ledger](../runs/sandbox-workflows/20261124T204108Z/calendar-fresh-2/tool-ledger.jsonl)
- No live stage reached the cutoff. The scripted probe verified that a stage stays unresolved and can make no new writes after the limit. [Offline probes](../scripts/check_hermes_workflow.py)

All 46 provider responses were HTTP 200, all requests selected MiniCPM5-15B-A2.5B, and the tools in each request matched the stage tool list. The sandbox passed all six isolation checks. The logs show five reads for unknown fixture IDs and two reads after successful submission. These seven calls were rejected and are outside the independent outcome score. [Grades and raw logs](../runs/sandbox-workflows/20261124T204108Z) · [Reproduction commands](HERMES-SANDBOX.md#submission-checks)

