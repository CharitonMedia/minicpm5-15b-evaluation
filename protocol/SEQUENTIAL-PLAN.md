# Sequential diagnostic testing — current instruction

The user replaced the bulk-batch approach on 2026-11-24. Run one case at a time. Do not resume the 72-attempt scheduler.

For each case:

1. State the operational objective and observable acceptance criteria before running it.
2. Give the small model a concise applicable task skill with concrete steps, deterministic checks, bounded correction, and stop/report rules. Keep user skill folders accessible; distinguish catalog listing from opening and following instructions.
3. Run one attempt and preserve the exact prompt, skill version, tools, outputs, timestamps, and verification evidence.
4. Diagnose the observed result: model error, ambiguous/incomplete prompt, missing/ineffective skill, tool/runtime error, incorrect evaluator expectation, or unresolved interaction. These are hypotheses until tested.
5. Change one relevant condition and rerun the same case. Preserve the first attempt. Use an additional held-out fixture before generalizing a tailored improvement.
6. Review the result and correction cost before selecting the next case. Creative/video-production cases remain on hold.

Delegated coding is a separate capability from unaided coding. Credit the builder for implementation and the supervisor for scoping, delegation, state tracking, independent verification, and accurate handover.

Proposed completion gate for the current chess-supervision case: observe builder exit; identify the final artifact hash; execute independently specified engine/browser checks; retain raw test outputs and screenshots; distinguish builder-reported checks from supervisor-executed checks; report complete only after all required evidence exists. A timeout must trigger a state check before launching duplicate work.

Do not insert a fixture's expected answer into a skill. A failed baseline is evidence, not proof of an inherent model limit. An assisted improvement is recorded as an assisted condition, not substituted for the baseline.

All evidence stays in the private GitHub repository. No automatic publication after release.
