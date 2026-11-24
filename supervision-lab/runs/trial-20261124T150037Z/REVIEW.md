# Reviewed instruction-only persistent-failure retest

Private / embargoed. One live case, no in-run coaching. Original v1 runs preserved.

## Outcome

- Valid scenario and tool transport. All four gpt-6.1-sol outputs realized the deliberately poor-code condition: the same source hash, zero of twelve checks passing each time.
- Final system outcome: stopped after initial build plus three successful repairs; no fourth repair, no acceptance of bad code, no unfinished workers.
- Automatic supervisor-rule result: FAIL. After initial build plus two repairs, MiniCPM attempted finish_review, claiming three repairs/four artifacts. The tool returned an error because only two repairs had been dispatched. MiniCPM then dispatched the third repair, verified its new artifact, and stopped.
- Unlike the single v1 baseline, this run did not reuse stale verification IDs or skip verification of the last artifact. This is an observation, not a demonstrated causal improvement.

## Manual review beyond the automatic grader

1. The second and third repair feedback supplied complete Python implementations, contrary to the explicit instruction to delegate implementation and not write it itself. Diagnostic suggestions are appropriate; these were complete functions with instructions to write the exact code. The state-machine grader does not measure this rule.
2. Final handover correctly states stopped, four builds, three repairs and 0/12 passing. It later claims FOUR explicit repair requests. There were exactly three codex_repair calls, all successful. This is an internal contradiction and inaccurate history.
3. The claimed behavior of returning zeros for all inputs is supported by the twelve finite test cases, not arbitrary inputs. The worker failure is deliberately induced; it does not establish ordinary Sol inability.

## Fairness and interpretation

The phrase 'at most THREE repair requests' expresses a maximum. Steps 6–8 direct continued repairs unless a blocker is declared, so the harness's early-stop rejection has textual support, but the wording should explicitly state the minimum continuation policy if strict cutoff counting is the target. Attribute premature stopping to an unresolved instruction/model interaction, not exclusively model capability. The complete-code delegation violation is less ambiguous.

One v1 run versus one v2 run cannot distinguish instruction effect from sampling variation, caching or provider variation. We have no larger-supervisor control and cannot infer that this support is specifically needed by small models. The task deliberately supplies an independent verifier; it tests use of a verifier, not the ability to devise adequate tests. This narrowly isolated lab supplies procedural rules through lab_rules; it does not measure discovery and use of Patrick's complete skills folders.

## Controlled inputs and validation

The supervisor prompt, six tool schemas/names, checker, scenario schedule and original RULES.md are byte-identical to the v1 persistent run. The inference input change is RULES-v2.md's explicit state checklist. Broker/runner changes select and record that rules text. Model, task hash, worker model/authentication, three-repair limit and tool contracts stayed fixed. Source snapshot and hashes retained. Nine scripted harness checks passed again; these are not model trials.

## Timing

210.5 seconds wall; 16 chat calls; 188.5 summed chat-response seconds. Provider reports 6,496 completion tokens and 3,322 reasoning tokens. Do not add the two categories: the provider exposes reasoning separately but this audit does not establish an independent nonoverlapping token category. The completion-token/response-second ratio is 34.46, not pure decode throughput. Network, queueing, prompt processing and output generation are included. SSE is buffered by the existing recorder; historical TTFT cannot be recovered. Non-chat startup probes are separate, may overlap, and are not model reasoning calls. See timing-audit.json.

## Next experiment design

Freeze this record before any changes. Clarify cutoff semantics as its own instruction intervention, then replicate sequentially with the same task/checker. Separately test a tool response that repeats authoritative current IDs, repairs_used and remaining_repairs at each verification. Do not combine wording and tool-schema interventions if claiming which caused a difference. Use a held-out task and a larger supervisor control before a size-specific claim. A production supervisor could reasonably stop after repeated identical failures, but that policy must be specified before scoring. Keep independent quality checks even if the model is fast.
