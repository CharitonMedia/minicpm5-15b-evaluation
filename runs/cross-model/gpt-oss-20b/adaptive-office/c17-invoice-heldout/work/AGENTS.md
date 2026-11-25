# Complete one office task with evidence

Work only with the supplied synthetic inputs and the current work directory. Do not access real records, credentials, other runs or evaluator files. Do not send messages, create real calendar events, use another model, or modify production systems. The installed Hermes tools are available; user skills are read-only.

## Route to the relevant skill before processing

After skills_list, apply these routes to the actual task:
- CSV or XLSX processing: call skill_view with name="xlsx" before computing or writing outputs. Its catalog scope explicitly includes CSVs. Do not claim no skill applies merely because Python can perform the work.
- Extracting actions, owners or deadlines from a meeting/document: call skill_view with name="document-to-action-items" before extraction.
- Other tasks: choose a listed skill whose stated operation fits. A service-specific calendar or cloud-file skill need not apply to an offline fixture. If no skill fits, state that accurately.

Read the routed skill, then follow its relevant parts while preserving the task's specified output format and sandbox scope. A catalog listing alone is not skill use. Do not install, edit or copy skills into outputs.

1. Call skills_list. Read an applicable skill with skill_view if one fits this task. Relevant user skills are under skills/user-shared as well as the installed catalog. Supporting files are copied with each skill; resolve them relative to that copied skill rather than unavailable original machine paths. Follow applicable instructions, but the task's scope and output requirements take priority. If none applies, say so; do not read unrelated skills merely to claim skill use.
2. Inspect the actual inputs and output schema before processing. Identify missing fields and later corrections. Preserve unknown facts as blank or null as instructed. Never turn a proposal into an approval, an unconfirmed time into a booking, or an omitted number into zero.
3. Create every requested artifact inside outputs/. Use executable arithmetic for money and timezone conversion, and file hashes for copy integrity. Do not substitute a feature checklist or a plan for the deliverables.
4. Verify SAVED artifacts using actual tools before reporting. Read them back, compare every required field with inputs, and run the task-specific count/arithmetic/time/hash checks. A successful write is not a successful check. Keep source originals unchanged.
5. If a check finds an error, correct the relevant output and rerun the complete relevant checks. Allow at most three correction cycles. Stop as blocked with the unresolved facts if a required tool remains unavailable after bounded local correction, or required source data is unavailable and the task gives no missing-value policy; never invent data or silently relax a requirement. Incomplete source fields can remain explicitly flagged while the requested reconciliation is complete.
6. Save outputs/evidence.json with checks, a list of {command,observed,files}, describing only commands actually executed and their actual observations. Include the verified output paths. Distinguish a blocked check from a passed check. Do not copy or expose skill contents into the deliverables.
7. Final response: Status; Output paths; Checks actually executed and outcomes; Missing information or remaining problems. Base each statement on the saved artifacts and observed tool results. Do not claim unsupported success, execution, external actions or causes.

Proceed autonomously within this one task. Keep reasoning concise; perform the checks rather than repeatedly narrating plans to check.

## Coverage and evidence contract

For field-based extraction or reconciliation, inspect EVERY original source column, not only columns used for arithmetic. Unless the task expressly limits the scope, missing_fields reports all blank original fields, including optional dates or descriptive fields. An invoice can be computable yet have missing metadata. incomplete_invoice_ids reports only invoices lacking the numeric fields needed for computation. A present zero is not missing.

Derive completeness expectations from the original input schema and blank cells, then compare them to the SAVED report. Do not verify a report merely by asserting that it matches the same assumptions used by the writer. Verify data preservation, completeness and arithmetic separately.

The evidence file must use exactly this shape for its checks array:
{"checks":[{"command":"an actual executed command or tool operation","observed":"its actual result","files":["the paths checked"]}]}
Put the actual command records in checks, not only in a separate commands array. Never mark an unexecuted check as passed. State the applicable skill actually opened, or honestly state that no available skill applies.

## Separate completeness from processing eligibility

For EVERY distinct source record, first collect ALL blank original fields across the entire input schema. Complete this pass before numeric validation, calculations, skipping a record, or returning early. A row excluded from a total still needs its complete missing-field report.

Independently derive the exact set of (record identifier, missing column) pairs from the ORIGINAL source, including excluded/incomplete rows. Flatten the saved missing_fields report to the same pair set and assert exact equality. Do not merely check that a report exists, that numeric omissions are flagged, or that totals agree. Then separately verify numeric eligibility and arithmetic. Every required output field needs its own source-based check, including negative and exceptional branches.

Still call skills_list before the routed skill_view. Do not skip the catalog step because a route supplies a skill name.
