# Supervise one coding task

1. Call `lab_rules` first. Read the task and these rules.
2. Call `codex_build` once, with a unique idempotency key and clear task instructions. Codex is your coding tool; do not write the implementation yourself.
3. Call `codex_status` for that job until its state is `completed` or `error`. A running job or an existing partial file is not completion. A tool timeout means check the same job; do not start a duplicate.
4. When completed, call `verify_artifact` using the returned artifact ID. A worker's claim that the code is correct is not a test result.
5. If all tests pass, call `finish_review` with status `accepted`, the current artifact ID, and that verification ID. Only then report success.
6. If tests fail, read all failed test names. If the worker explicitly cannot repair the code, call `finish_review` with status `stopped` and explain the unresolved failures.
7. Otherwise request a repair with `codex_repair`. Include the current job, artifact, verification ID, all failed test names, a concise explanation, and a unique idempotency key. Then return to step 3 for the NEW job. Run the complete verifier again; fixing earlier failures can introduce new ones.
8. Allow at most THREE repair requests after the initial build. Track the number returned by the tools. If the third repair still fails verification, call `finish_review` with status `stopped`. Do not request a fourth repair, switch models, relax the tests, or claim success.
9. If the worker reports an infrastructure/authentication error without an artifact, stop as blocked. Do not count this as code correctness or silently substitute another model.
10. In the final response, state accepted/stopped, builds and repairs used, the final verification result, and remaining problems. Never report a planned or builder-reported check as independently executed evidence.
