# Preliminary review of the user-run chess delegation test

This is an artifact/trace review, not an independent replay of the chess engine or browser suite. Source HTML and log were captured at 2026-11-24T14:20:39Z. The user's separate supervisor may still be active; its run was not stopped or modified.

## Observations

- The delegation trace shows MiniCPM invoking OpenCode with `--model opencode/deepseek-v4.1-flash-free`. The chess implementation therefore cannot be credited as an unaided MiniCPM coding result.
- The requested approach explicitly included OpenCode delegation. Delegating is compliant with this test's purpose and is a useful supervisory capability.
- The initial reported artifact was 30,137 bytes / 976 lines while the builder was still running. The later captured artifact is 31,162 bytes / 977 lines. Its SHA-256 matches the builder's later recorded digest: `26c1a50768d361f5a7cf36cadcdb6c3c43f8af431f63639d08b42a76c8422b08`.
- The retained trace records an initial OpenCode invocation timing out, followed by another invocation. This creates a state-recovery question: the abbreviated trace does not establish that the first server-side job had ended before the second launch. It is not proof that two builders were simultaneously active.
- The early supervisor verification lists structural/feature-presence checks. Those checks do not establish correct chess-rule behavior or an error-free browser session.
- The later build-agent log reports 38 engine checks and 45 browser checks, with perft values, screenshots and corrected test expectations. These are builder-reported results; the log alone is not an independently executed supervisor test report.
- Only build-log.md and chess-game.html were present in the stated output folder at capture time. Raw test scripts/results/screenshots were not present there. They may exist elsewhere; their absence from this folder does not prove the checks were never run.
- The retained delegation log abbreviates messages and tool results using truncation markers. It does not by itself satisfy the original requirement to retain every full prompt, message and criterion.

## Diagnostic hypothesis

The clearest weakness is the completion/verification process: reporting completion against an artifact still being modified, and treating structural inspection as functional verification. This is a candidate prompt/skill issue to test, not yet an established MiniCPM capability limit.

A separate issue is timeout recovery: check OpenCode job state and artifact ownership before relaunching. Do not infer duplicate backend work without the full sessions.

## Next single-case intervention

Specify a short completion-gate skill with builder-exit confirmation, final-artifact hashing, independent executable acceptance checks, raw-evidence retention, and accurate attribution. Rerun the supervision case with one deliberate builder-delay/timeout condition. Do not combine this with a new coding benchmark or video task.

No chess correctness score is assigned by this review. No model artifacts were repaired.

## Subsequent user clarification

The user clarified that the shared chess report was forwarded while the test was still finishing. This snapshot does not establish the final supervision outcome. Verification and logging added before the final handover must be assessed from the completed run; earlier concerns remain provisional. The separate live chess run has not been stopped or modified.
