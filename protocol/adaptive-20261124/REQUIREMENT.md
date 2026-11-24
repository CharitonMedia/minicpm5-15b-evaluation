# Evidence contract for a small-model workflow

Candidate design distilled from this private adaptive campaign. This document itself is not a separately validated universal skill. Exact tested versions are RULES-v6.md in supervision-lab and OFFICE-v1 through OFFICE-v4 here. See REPORT.md and cycles.json for failures, interventions and qualifications.

## Define the task before delegating or processing

Specify the actual output schema and the meaning of each field. Distinguish missing metadata, missing computation inputs, zero values, unconfirmed proposals and explicit approvals. Define duplicate handling, rounding, timezone interpretation and stop conditions where relevant. Do not leave a checker to supply an unstated business rule.

Route by the actual operation supported by a skill's body. A broad file-format label does not prove a task-specific workflow exists. When a route already names a verified appropriate skill, a production workflow can open it directly; redundant catalog steps add latency and another obedience requirement. Keep the experiment's ordered-step failures in the research record rather than retroactively passing them.

## Let tools own mutable state

For delegated jobs expose current job ID, completion state, current artifact ID/hash, current verification ID, builds, repairs used and repairs remaining at the decision point. A new artifact invalidates old verification even when the bytes match, the worker says it cannot repair, or the builder claims success. Never count attempts from prose. Use idempotency keys and distinguish a rejected call from a successful new job.

Keep roles explicit. A supervisor that is assigned delegation-only work should send observed failures and violated requirements, not replacement implementation code. Direct office processing is a different role and may legitimately write processing/checking scripts.

## Check coverage independently of the writer's assumptions

For field reporting, derive every missing-field pair from the original input schema and every record BEFORE eligibility checks or early exits. Compare that entire pair set to the saved report, including records excluded from totals. Separately compare original field preservation, eligibility, per-line arithmetic and aggregate totals.

For dates, use date-aware timezone libraries and check UTC instants, local clock values/offsets, duration and source availability. For file operations, check the source inventory, destination inventory, path mapping and hashes, while preserving originals. For action extraction, check corrections, ownership, dates, unresolved items and proposals against source passages.

An agent's own tests can faithfully verify the wrong interpretation. A passing count is meaningful only when required criteria are covered. Supplied external checkers remain the trust anchor in the coding lab; neither those finite cases nor a second model's opinion proves arbitrary correctness.

## Bound correction and report from actual evidence

Declare a repair ceiling, blockers and any no-progress policy in advance. The lab deliberately requires all three repairs to test counting; that is not a recommended minimum for every production task. Do not reset the counter, rebuild as an escape, relax tests or substitute a model silently.

Read saved outputs back. Preserve actual commands/results and input/output identities. Report status, counts, outputs, executed checks and unresolved information from observed receipts and artifacts. Keep data correctness, operational sequencing, skill selection/opening/application and presentation fidelity as separate review dimensions.

## What this campaign cannot establish

No minimum sufficient prompt, universal reliability threshold, size-specific effect or open-source release assumption is established. The final supervision candidate has only a small, selected set of confirmations. OFFICE-v3 failed the held-out invoice; OFFICE-v4 was then tuned on that same fixture. A successful retest does not restore its status as an untouched holdout. Later different task families test transfer, not a fresh invoice generalization claim.

Proposed after cycle19, not retested: make required provenance a structured output field for every extracted action (source file plus section/page/line locator), and validate its presence and actual source support. A source file hash and a statement that a skill was followed do not satisfy per-record citation requirements.
