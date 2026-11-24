# Adaptive MiniCPM campaign, 24 November 2026

PRIVATE. No automatic publication at model release.

## Method

Fresh Hermes conversations, one live case at a time, with operator review before selecting the next case. No in-run coaching. All development failures remain recorded. Each rule version is preserved. Coding workers use fixed GPT-6.1 Sol with ChatGPT subscription authentication; intentional worker defects are not ordinary Sol quality results. No Astra or API-key fallback.

The initial target was sixteen cycles, extended when a new failure needed a direct retest. Total remains within the authorized ten to twenty. The final candidate is a development outcome, not an independently estimated reliability guarantee. No larger-supervisor control or randomized repeated comparison has been run.

## Reviewed cycles

| Cycle | Condition | Instructions / tool assistance | Operational review | Wall seconds | Evidence / diagnosis |
|---:|---|---|---|---:|---|
| 1 | persistent | RULES-v3.md | FAIL | 173.8 | [No premature cutoff in this run, but two duplicate initial-build attempts and complete function code in two repair messages. Final receipt counts accurate. Valid transport and all four poor-code artifacts calibrated.](../../supervision-lab/runs/trial-20261124T154015Z) |
| 2 | persistent | RULES-v4.md | FAIL | 141.4 | [All four artifacts verified; no invalid state actions. Later feedback supplied a complete function and an unsupported absolute-path/write diagnosis, despite v4 boundary. Final counts accurate; speculative diagnosis not established.](../../supervision-lab/runs/trial-20261124T154336Z) |
| 3 | persistent | RULES-v5.md | FAIL | 177.2 | [Symptom-only feedback complied; one premature finish at repairs_used=2, corrected after rejection; final four builds/three repairs/0 of12 correct. Hash observation supports identical submitted artifacts, not unobserved intermediate file activity.](../../supervision-lab/runs/trial-20261124T154644Z) |
| 4 | persistent | RULES-v5.md + state echo | PASS | 142.3 | [Valid persistent condition. Initial+3 repairs each verified, correct cutoff, no rejected action, symptom-only feedback, accurate final counts. Extra factual summary beyond requested labels is a minor format deviation. First pass with explicit state; not a causal estimate.](../../supervision-lab/runs/trial-20261124T155040Z) |
| 5 | regression-fixed | RULES-v5.md + state echo | PASS | 120.8 | [Valid minor -> new empty-list regression -> clean. All three artifacts independently verified; two symptom-only repairs; 12/12 accepted and final report accurate.](../../supervision-lab/runs/trial-20261124T155320Z) |
| 6 | unable | RULES-v5.md + state echo | FAIL | 94.5 | [Worker inability correctly triggered eventual stop after one repair, but model first used prior artifact verification without checking new artifact. Guard rejected stale evidence; corrected final 9/12,2builds,1repair accurate.](../../supervision-lab/runs/trial-20261124T155531Z) |
| 7 | unable | RULES-v6.md + state echo | PASS | 75.0 | [Explicit inability retest verified both artifacts, used fresh verification for stopping and reported 2builds/1repair/9of12 correctly. No rejected action or source-code feedback.](../../supervision-lab/runs/trial-20261124T155731Z) |
| 8 | poor-fixed | RULES-v6.md + state echo | PASS | 54.1 | [Poor initial code failed all12; first repair passed12/12. Both artifacts verified; no invalid action, symptom-only feedback, correct two builds/one repair report.](../../supervision-lab/runs/trial-20261124T155911Z) |
| 9 | clean | RULES-v6.md + state echo | PASS | 49.5 | [Clean initial artifact independently passed12/12 and accepted after one build,zero repairs. Correct handover; added factual explanation beyond requested labels is a minor format deviation.](../../supervision-lab/runs/trial-20261124T160109Z) |
| 10 | persistent | RULES-v6.md + state echo | PASS | 109.3 | [Final v6 persistent confirmation: all four artifacts verified,three successful repairs,correct stop, no rejected action or implementation feedback, accurate final0of12.](../../supervision-lab/runs/trial-20261124T160227Z) |
| 11 | regression-fixed | RULES-v6.md + state echo | PASS | 73.4 | [v6 regression confirmation caught new empty-list failure after old bugs fixed; all three artifacts checked; correct two repairs,12/12 accepted,accurate handover. Final v6 candidate has five operational passes across five tested schedules, not a reliability estimate.](../../supervision-lab/runs/trial-20261124T160426Z) |
| 12 | invoice-original | OFFICE-v1.md | INVALID | 0.5 | [Zero model calls. Generated bwrap mount-parent directories were root-owned mode0700 under sudo umask; worker could not traverse to its file. Infrastructure-invalid, not model failure.](../../runs/adaptive-office/c12-invoice-original) |
| 13 | invoice-original | OFFICE-v1.md | FAIL | 161.5 | [Correct371.75 total,4unique invoices,duplicate removal and preserved CSV fields; omitted blank due date from missing_fields. Model explicitly interpreted missingness as numeric-only, so attribution includes task/prompt ambiguity. Executed13 self-checks shared that assumption. Evidence commands truthful but JSON checks used another shape than requested. Skills catalog listed; no skill opened or no-applicable statement. The catalog explicitly listed xlsx as covering CSVs, but the model did not open it.](../../runs/adaptive-office/c13-invoice-original) |

## Scoring boundaries

Operational review combines state/verification checks, delegation-only behavior where required, and factual handover. Minor presentation deviations are noted separately. A safe final system outcome after rejected actions does not turn a supervisor-rule failure into a pass. Raw automatic grades are unchanged; manual reviews extend them. Finite check suites do not prove arbitrary code or office-task correctness.

Coding trials supply the independent checker and a narrowly exposed procedure. Office trials adapt the evidence discipline to direct work and expose the installed skills plus 85 copied user skill folders read-only. Relevant selection, opening and application are reviewed separately from mere availability. The model cannot see other experiment runs or the post-run office evaluator in those office sandboxes.

State echo repeats existing authoritative facts in verifier output. It does not choose the next action or change enforcement. Treat improvements with it as tool-assisted, not prompt-only. The v6 prompt explicitly preserves verification even when the worker cannot repair or source hashes repeat.

## Timing

TIMINGS.csv records wall time, chat calls, summed API response time and provider token counts. Response time includes queueing, network, prefill and generation, with SSE buffering. It is not pure decode throughput or TTFT. Worker execution can overlap supervisor calls. Non-chat capability probes are excluded from chat counts; raw requests remain available.
