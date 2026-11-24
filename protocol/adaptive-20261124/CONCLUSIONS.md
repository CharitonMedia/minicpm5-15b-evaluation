# Findings after twenty attempted cycles

Completed 20 sequential attempts: 19 live model trials and one infrastructure-invalid launch with zero model calls. The live trials comprise 11 delegated coding-supervision cases and 8 direct office cases. All cases were reviewed before selecting the next; development failures and revised interpretations remain in the record. This is adaptive development, not a blinded comparative benchmark.

| Result | Observed | Practical limit |
|---|---|---|
| Final supervision candidate, RULES-v6 plus state echo | 5/5 operational passes: explicit inability, poor-code repair, initially clean code, persistent failure cutoff, regression repair | Small selected set; some final-format deviations; not universal instruction fidelity |
| All live office trials | 6/8 passed independent objective data checks | Two missing-field reporting failures; correctness alone does not mean full skill compliance |
| Latest OFFICE-v4 data results | 4/4 correct on invoice retest, DST calendar, meeting actions and file preservation | Invoice was retuned on its failed holdout; not a fresh invoice holdout |
| Latest OFFICE-v4 procedural review | Calendar and file operations passed operational review; invoice order and meeting citations still violated instructions | A prompt-only guarantee was not established |

## What held up

The strongest tested design paired a short explicit state procedure with authoritative facts repeated at the decision point. The verifier returned the current job, repairs used/remaining, build count and worker ability. It did not choose the next action or suppress rejected actions. Role-specific symptom-only feedback reduced implementation drift. The blocker rule had to state that inability to repair does not waive checking a newly returned artifact.

For office work, criteria needed to be explicit and independently derived from source data. Separating all-column completeness from numeric eligibility fixed the observed invoice omissions on retest. Timezone arithmetic handled the US/UK DST mismatch. Meeting data preserved the corrected owner, unknown dates and unconfirmed proposals. File work preserved all five originals and copies with correct categories, relative index paths and hashes.

## What did not hold reliably

Generic instructions to verify did not ensure coverage: a self-written checker passed the same mistaken numeric-only missingness assumption as the writer. The supposedly improved invoice procedure then failed its held-out row containing both a missing date and missing quantity. The revised full-field pair comparison passed only after that failure informed another revision.

Reading a skill did not ensure application. The meeting run opened document-to-action-items but omitted its explicit per-action source-location citations. The invoice retest also opened its routed skill before listing the catalog despite an explicit ordering instruction. Keep data correctness, tool sequencing, relevant skill application and presentation as separate measurements.

## Corrections to the evaluation itself

The xlsx catalog description mentions CSVs, but its body mainly addresses workbook operations and CSV conversion. We withdrew the initial definite judgment that not opening it proved an invoice-skill-selection failure. Cycle14 is a qualified data pass with unresolved applicability, and its original judgment is retained in review_history. Explicit routing tests whether a named route is followed; it does not prove that the skill improves invoice reconciliation.

The catalog-before-named-route step and a mandatory three-repair exhaustion policy are deliberate obedience tests, not necessarily optimal production workflows. Likewise the lab forbids cached verification reuse even for identical source hashes. A production policy could explicitly permit safe content-addressed reuse under appropriate verifier/environment/determinism assumptions.

One office launch failed because our bwrap mount-parent permissions blocked the worker before inference. It is infrastructure-invalid, never a model failure. Separately, Hermes appended a historical failed-write warning after the calendar run had created and validated evidence.json through Python serialization. Raw model response versus postprocessed final and actual file state establish that distinction. MiniCPM's three malformed JSON candidates were real, but recovery was also real.

## Recommended boundary

Use concise task-specific procedures, operation-based skill routing, current tool-owned state, typed schemas and independently checked completion criteria. For repeated structured office tasks, let deterministic code own totals, date conversion, inventories and missing-field extraction; use the model for routing, interpretation and escalation. Prefer structured JSON serialization to manually escaped multiline JSON.

Do not rely on additional prose or self-reflection alone to enforce completeness, citations or cutoff state. Required provenance should be a validated field per action, not a claim that a skill was followed. This last citation-contract improvement is proposed, not retested within the campaign.

The results do not establish a minimum sufficient prompt, a size-specific need for scaffolding, an ordinary quality ranking of Sol (its faults were instructed), or a release/license/adoption prediction. A larger-supervisor control and fresh held-out tasks remain necessary for broader claims. No publication is authorized automatically when the model is released.
