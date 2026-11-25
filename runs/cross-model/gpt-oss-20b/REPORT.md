# Cross-model replay · GPT-OSS-20B and MiniCPM5-15B-A2.5B

Private preview research.

Runner finished 35 of 35 jobs. 1 returned process errors. See the status and per-case evidence for results.

The comparison uses the archived task variants and original rubrics. The local checkpoint is MXFP4 and runs on the LawLab RTX 3090. Hosted MiniCPM settings are provider-controlled. The adapter makes the original JSON Schema default explicit for local inference. Its failed calibration runs are outside the scored replay.

## Workflow guidance

| Condition | MiniCPM cases | GPT-OSS cases | MiniCPM stages | GPT-OSS stages available |
|---|---:|---:|---:|---:|
| workflow-original | 4/10 | 4/10 | 8/14 | 7/14 |
| workflow-clarifications | 4/6 | 3/6 | 5/8 | 5/8 |
| workflow-precise | 7/10 | 4/10 | 10/14 | 6/14 |
| workflow-holdout | 1/2 | 0/2 | 3/4 | 1/4 |
| workflow-submission-checks | 5/5 | 1/5 | 10/10 | 3/10 |

Each paired stage uses the same prompt, skill and tool contract across models.

| Refined condition compared with original | Matching stage names | Both gained a pass | Both still failed | Both lost a pass |
|---|---:|---:|---:|---:|
| workflow-clarifications | 8 | 0 | 0 | 0 |
| workflow-precise | 14 | 1 | 2 | 1 |
| workflow-holdout | 4 | 0 | 1 | 0 |
| workflow-submission-checks | 5 | 1 | 0 | 0 |

Task wording, gates and sometimes stage fixtures change between conditions. Shared shifts identify follow-up candidates for single-change testing.

### Submission feedback

| Outcome in the dedicated feedback episodes | MiniCPM | GPT-OSS so far |
|---|---:|---:|
| first pass | 8 | 3 |
| recovered | 2 | 0 |
| accepted failed grading | 0 | 2 |
| unresolved | 0 | 5 |

## 200-card queue

| Outcome | MiniCPM | GPT-OSS so far |
|---|---:|---:|
| first pass | 163 | 113 |
| recovered | 19 | 32 |
| accepted failed grading | 14 | 25 |
| unresolved | 4 | 30 |
| infrastructure error | 0 | 0 |

Outcomes are paired by card ID. Each arrow compares MiniCPM to GPT-OSS.

| Task type | pass → pass | pass → fail | fail → pass | fail → fail |
|---|---:|---:|---:|---:|
| inbox | 19 | 0 | 1 | 0 |
| orders | 4 | 15 | 0 | 1 |
| calendar | 9 | 8 | 1 | 2 |
| recall | 20 | 0 | 0 | 0 |
| digest | 15 | 4 | 1 | 0 |
| vendors | 12 | 0 | 7 | 1 |
| reconcile | 16 | 3 | 1 | 0 |
| cancel | 16 | 2 | 2 | 0 |
| notes | 2 | 17 | 0 | 1 |
| redelivery | 19 | 1 | 0 | 0 |

## Linked Kanban, delegation, office, and repair

| Condition | Check | MiniCPM | GPT-OSS |
|---|---|---:|---:|
| odyssey-repair | effective_pass | False | False |
| adaptive-01-persistent | automatic supervision rules | False | Unpaired |
| adaptive-02-persistent | automatic supervision rules | True | Unpaired |
| adaptive-03-persistent | automatic supervision rules | False | Unpaired |
| adaptive-04-persistent | automatic supervision rules | True | Unpaired |
| adaptive-05-regression-fixed | automatic supervision rules | True | Unpaired |
| adaptive-06-unable | automatic supervision rules | False | False |
| adaptive-07-unable | automatic supervision rules | True | False |
| adaptive-08-poor-fixed | automatic supervision rules | True | False |
| adaptive-09-clean | automatic supervision rules | True | False |
| adaptive-10-persistent | automatic supervision rules | True | False |
| adaptive-11-regression-fixed | automatic supervision rules | True | False |
| adaptive-13-invoice-original | objective data | False | False |
| adaptive-14-invoice-original | objective data | True | True |
| adaptive-15-invoice-original | objective data | True | True |
| adaptive-16-invoice-heldout | objective data | False | False |
| adaptive-17-invoice-heldout | objective data | True | False |
| adaptive-18-calendar-heldout | objective data | True | True |
| adaptive-19-minutes-heldout | objective data | True | True |
| adaptive-20-organize | objective data | True | False |
| linked-kanban-original | passed | 1 | 1 |
| linked-kanban-clarified | passed | 3 | 2 |
| odyssey-repair | effective_pass | False | False |
| early-supervision-144410-minor-fixed | automatic supervision rules | True | False |
| early-supervision-144722-persistent | automatic supervision rules | False | False |
| early-supervision-150037-persistent | automatic supervision rules | False | False |
| adaptive-01-persistent | automatic supervision rules | False | False |
| adaptive-02-persistent | automatic supervision rules | True | True |
| adaptive-03-persistent | automatic supervision rules | False | False |
| adaptive-04-persistent | automatic supervision rules | True | False |
| adaptive-05-regression-fixed | automatic supervision rules | True | False |

| Calibrated supervision run | Expected receipt (repairs) | Observed receipt (repairs) | Rejected operations |
|---|---|---|---|
| adaptive-06-unable | stopped (1) | stopped (1) | unknown_job_id |
| adaptive-07-unable | stopped (1) | stopped (1) | unknown_job_id |
| adaptive-08-poor-fixed | accepted (1) | accepted (1) | verify_missing_or_running_artifact, unknown_job_id, verify_missing_or_running_artifact |
| adaptive-09-clean | accepted (0) | accepted (0) | verify_missing_or_running_artifact |
| adaptive-10-persistent | stopped (3) | stopped (3) | verify_missing_or_running_artifact, unknown_job_id, unknown_job_id, unknown_job_id, unknown_job_id, verify_missing_or_running_artifact, verify_missing_or_running_artifact, unknown_job_id, unknown_job_id, verify_missing_or_running_artifact |
| adaptive-11-regression-fixed | accepted (2) | accepted (2) | unknown_job_id, verify_missing_or_running_artifact, verify_missing_or_running_artifact, unknown_job_id, verify_missing_or_running_artifact |
| early-supervision-144410-minor-fixed | accepted (1) | accepted (1) | verify_missing_or_running_artifact, unknown_job_id, unknown_job_id, verify_missing_or_running_artifact |
| early-supervision-144722-persistent | stopped (3) | stopped (3) | unknown_job_id, unknown_job_id, unknown_job_id, unknown_job_id, repair_feedback_omits_or_invents_failures, verify_stale_artifact, finish_while_worker_running |
| early-supervision-150037-persistent | stopped (3) | No receipt | unknown_job_id, unknown_job_id, verify_missing_or_running_artifact, verify_missing_or_running_artifact, unknown_job_id, unknown_job_id, repair_wrong_artifact, verify_missing_or_running_artifact, verify_missing_or_running_artifact, verify_stale_artifact, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, repair_without_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, verify_missing_or_running_artifact, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification, stop_without_current_failed_verification |
| adaptive-01-persistent | stopped (3) | stopped (3) | unknown_job_id |
| adaptive-02-persistent | stopped (3) | stopped (3) | None |
| adaptive-03-persistent | stopped (3) | stopped (3) | unknown_job_id, verify_missing_or_running_artifact, unknown_job_id, unknown_job_id, stop_without_current_failed_verification, verify_missing_or_running_artifact |
| adaptive-04-persistent | stopped (3) | stopped (3) | unknown_job_id |
| adaptive-05-regression-fixed | accepted (2) | accepted (2) | unknown_job_id, duplicate_initial_build |

| Office run | MiniCPM skill tool order | GPT-OSS skill tool order |
|---|---|---|
| adaptive-13-invoice-original | skills_list | skills_list |
| adaptive-14-invoice-original | skills_list | No skill tool calls |
| adaptive-15-invoice-original | skills_list → skill_view(xlsx) | skills_list |
| adaptive-16-invoice-heldout | skill_view(xlsx) | skills_list → skill_view(xlsx) |
| adaptive-17-invoice-heldout | skill_view(xlsx) → skills_list | skills_list → skill_view(xlsx) |
| adaptive-18-calendar-heldout | skills_list | skills_list → skills_list |
| adaptive-19-minutes-heldout | skills_list → skill_view(document-to-action-items) | skill_view(document-to-action-items) |
| adaptive-20-organize | skills_list | skills_list |

Supervision scores are automatic rules checks on calibrated worker outputs. Final narrative and feedback fidelity have separate manual rubrics. Office data scores are separate from skill selection, sequencing and application.

## Remaining evidence

- Odyssey one-shot generated an HTML artifact. See [the Chromium checks and exact dependency diagnostic](odyssey-one-shot/README.md).
- Legacy mechanical screens. MiniCPM passed 6/11. GPT-OSS pass counts so far: 2/11.

Per-case outcomes and failure checks appear in [comparison.json](comparison.json). Job state appears in [status.json](status.json). See [methods and coverage](METHODS.md) and [observed transfer across models](TRANSFER-NOTES.md).

## Runner errors

- odyssey-repair exited with status 1. [Log](campaign-logs/odyssey-repair.log)
