# Observed transfer across models

These observations describe completed, paired episodes. The [comparison report](REPORT.md) tracks the remaining replay.

## The invoice completeness rule transferred

The two models reconciled the same invoices and each submitted an empty missing-fields list with the early instructions. Invoice INV-104 had a blank due date and enough information to compute its charge. The revised instructions explicitly separated completeness of all original columns from eligibility for arithmetic. Both models then reported the missing due date and passed every objective data check. GPT-OSS did not call the skill tools in that passing run, so the objective result is separate from the prescribed skill workflow.

- MiniCPM [early output](../../adaptive-office/c13-invoice-original/work/outputs/reconciliation.json) and [revised output](../../adaptive-office/c14-invoice-original/work/outputs/reconciliation.json).
- GPT-OSS [early output](adaptive-office/c13-invoice-original/work/outputs/reconciliation.json) and [revised output](adaptive-office/c14-invoice-original/work/outputs/reconciliation.json).

The held-out invoice with two blanks exposed the same interpretation again. Initially both models listed only the missing quantity. The further clarification told both to enumerate all blank cells before deciding which rows qualify for arithmetic. Both then found the due date and quantity. GPT-OSS also inserted complete invoices and a duplicate row into the missing-fields list, so its complete submission still failed. [First held-out output](adaptive-office/c16-invoice-heldout/work/outputs/reconciliation.json) · [Revised held-out output](adaptive-office/c17-invoice-heldout/work/outputs/reconciliation.json)

## The broad workflow guidance had different results

Both models passed 4 of 10 cases under the original workflow instructions. The precise variant raised MiniCPM to 7 of 10. GPT-OSS again passed 4 of 10 and the passing set changed. Several changes were bundled in the variant, including clearer wording, a short skill, stage tool restrictions and read-back requirements. This comparison captures the behavior of the bundle.

## The deterministic gates applied to both models

The tool rejected attempts to submit without an action read-back and attempts with the wrong result fields. MiniCPM passed all 10 dedicated submission stages, including two recoveries. GPT-OSS passed three on the first try, recovered none, and had five unresolved stages and two accepted submissions that failed independent grading. The shared gate therefore prevented observable errors even when GPT-OSS failed to complete the repair. Independent grading still mattered for submissions that passed the gate.

Across the first six calibrated supervision replays, GPT-OSS reached the expected accept or stop decision and repair count every time. The strict procedural rubric failed each time for rejected operations, such as calls with unknown job IDs or verification attempts before a current artifact was ready. Broad completion, final receipt accuracy and admissible tool behavior are distinct measures.

## Opening the skill did not guarantee applying it

Both models opened the named action-extraction skill and passed the objective meeting-minutes data rubric. Neither included the file-and-page or section citations required by the skill for individual actions. GPT-OSS opened the correct skill directly and skipped the requested catalog step. [GPT-OSS actions](adaptive-office/c19-minutes-heldout/work/outputs/actions.csv) · [MiniCPM actions](../../adaptive-office/c19-minutes-heldout/work/outputs/actions.csv)
