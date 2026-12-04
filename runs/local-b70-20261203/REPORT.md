# Local MiniCPM5-15B-A2.5B evaluation

**December 3, 2026 | Hardware baseline**

The official `Q4_K_M` checkpoint generated correct answers on a single Intel Arc Pro B70 and on an 8 GiB RTX 2080 Super with CPU/RAM offload. The repeated 2080 runs generated 128 tokens each at **30.42–34.34 tokens/s**, with a median of **32.54 tokens/s**.

| Hardware | Placement | Configured context | Verified result |
| --- | --- | ---: | --- |
| Intel Arc Pro B70, 32 GB class | All model layers on the B70, Vulkan | 286,720 tokens, one slot | Correct arithmetic smoke answer and correct typed tool arguments with thinking off and on. The two short tool requests decoded at 70.47 and 72.29 tokens/s. |
| NVIDIA GeForce RTX 2080 Super, 8 GiB | Eight GPU layers, remaining weights backed by system RAM, KV cache on host, Vulkan | 8,192 tokens, one slot | Correct arithmetic smoke answer. Three fixed-length runs decoded 128 tokens each with zero context truncation. |

Q4_K_M weighs 9,115,883,936 bytes, about 8.49 GiB. A full-GPU load exceeds the RTX 2080 Super’s 8 GiB before runtime overhead. The offload test ran alongside the card’s existing workloads and ended after measurement. The host process showed about 7.07 GiB resident memory at the final sample. The card reported 6,454 MiB used in total, including its other workloads.

The B70 tool calls checked protocol and arguments. Their short decode spans are smoke figures. The 286,720-token setting is server capacity. Effective recall is being measured in the evaluation replay.

The replay uses the archived context fixtures, office and supervision cases, and CartKey tasks. Completed local scores will be added as each suite is verified. The [hosted results](../../docs/EVALUATION-PAPER.md) give the comparison conditions. [Local recipe plan](../../docs/LOCAL-RECIPE-PLAN.md)

## Reproduce the hardware check

- Checkpoint `openbmb/MiniCPM5-15B-A2.5B-GGUF`, revision `9f0e57b2c67d789c4d746ea10090653fa37886c9`, file `MiniCPM5-15B-A2.5B-Q4_K_M.gguf`. The [metrics file](hardware-baseline.json) has the verified SHA-256.
- Engine llama.cpp `b12847` at `e18d1b21505423004e48b85403e3c699407e97c1`, with Vulkan on both cards. The 2080 used `-c 8192 -ngl 8 --no-kv-offload`, 8 CPU threads, batch size 384, and microbatch 192.
- The 2080 sampled the native completions endpoint with a 23-token prompt, greedy decoding, 128 forced output tokens, and prompt caching disabled. The full timings are in the [metrics file](hardware-baseline.json).

## Doc Tender first pass

The local model produced schema-valid labels for **8/8 short documents**, matched **40/40** core field checks, and included the expected parties in all eight cases. The replay reused the archived labeler projection and extracted synthetic inputs.

Both longer filing-stamp requests hit the original 120-second HTTP read timeout during the shared B70 replay. These runs have no returned label to score. The longer-timeout retry is a separate transport comparison. [First-pass field results](doc-tender-first-pass.json)

## Doc Tender extended deadline

The two filing-stamp requests returned in **200.4 s** and **181.5 s** with the read deadline extended to 900 seconds. Both labels passed schema validation and included their expected parties. The in-window case matched all five fields. The past-cap case matched four of five fields and selected the wrong document date. These retries ran on the shared B70 with warm prompt caches. [Retry field results](doc-tender-retry.json)

## 8K context replay

| Task | Local score |
| --- | ---: |
| RULER key retrieval | 1/1 |
| RULER variable tracking | 5/5 |
| RULER common-word extraction | 0/10 |
| MRCR v2 two-needle passage recall | 1.0 similarity |
| Synthetic plain-text extraction | 0/10 |
| Synthetic PDF text extraction | 11/11 |

The two zero scores exhausted their generation budgets without final answers. The PDF case matched 11/11 fields at both output budgets. Its 8K archive band corresponds to 10,411 input tokens at the local tokenizer. The model received extracted text with page markers. This section covers six fixtures. [Per-request scores, token counts, and finish reasons](context-8k.json)

## First 64K MRCR result

The first 64K two-needle MRCR v2 case returned an answer with **0.047 similarity**. The engine processed all 62,056 prompt tokens in 241.9 seconds, generated 1,405 tokens, and ended with its normal stop reason. Total request time was 339.2 seconds. The case therefore completed within the client deadline and its low score is an answer-quality result. The B70 was shared with the replay harness during this request. [First 64K result and timing](context-64k-first.json)

## LongDocURL evidence-window replay

The B70 matched **0/4 references** across the four archived evidence windows. Three requests returned final answers that failed normalized exact match. The OCR table-or-figure case used all 8,192 generation tokens without a final answer. The model received extracted page text, including OCR text where applicable. Each request used temperature 0 and seed 42. The full-text LongDocURL replay is a separate set of six fixtures. [Per-case scores and timing](longdocurl-oracle-and-runner-evidence.json)

## Local replay deadlines and checkpoints

| Stage | Observed outcome | Deadline and checkpoint |
| --- | --- | --- |
| Direct context | The initial launch of the first 64K MRCR case left no finished case record. | The resumed run raised the HTTP read deadline from 1,200 to 10,800 seconds and retained completed records. |
| Hermes original workflow | The run reached its 1,500-second wall limit. Seven stages had grades, five passed. These grades cover four whole cases, two of which passed. | The six remaining cases are queued with a 3,600-second sandbox wall limit. The current sandbox bridge uses a 540-second read deadline. |
| OpenBot inbox smoke | The harness stopped waiting after 240 seconds. It recorded ten provider requests and no verified outcome. | The smoke timeout is excluded from the campaign score. |

[Checkpoint counts and deadline evidence](longdocurl-oracle-and-runner-evidence.json)

## Hermes workflow and linked Kanban results

Four Hermes workflow variants finished on the B70. The sandbox exposed synthetic tools through an isolated runner. A case passed only when every stage passed its checker. The final summaries agree with the individual stage grades and account for every planned case in these four variants.

| Workflow | Cases passed | Stages passed |
| --- | ---: | ---: |
| Targeted clarifications | 4/6 | 6/8 |
| Precise procedure | 5/10 | 9/14 |
| Fresh-record holdout | 1/2 | 3/4 |
| Typed submission and receipts | 4/5 | 8/10 |

The linked calendar and Kanban replay passed **1/7** checks with the original instructions and **6/7** with the clarified instructions. Both runs saved all three phase checkpoints. The clarified run verified that the reschedule committed despite the simulated timeout and that the restarted agent finished the agenda without replaying the calendar write. The cancellation-and-agenda check failed in both runs. The original workflow's separate six-case remainder is still queued.

## Context checkpoint and generation-budget retries

Both 64K MRCR v2 cases returned final answers. Similarity was **0.047** and **0.079** at 62,056 and 62,227 input tokens. In the 64K RULER sample, both exact-key retrieval requests passed. Both common-word extraction requests exhausted 8,192 generation tokens without a final answer and scored 0/10 each. At this checkpoint, four of the six planned primary RULER requests in this band had scores.

The first three full-text LongDocURL requests returned answers at 24,693 to 48,647 input tokens. All three failed normalized exact match. Three more full-text requests were pending at that checkpoint.

| Archived case | Earlier generation budget and result | Result at a 65,536-token budget |
| --- | --- | --- |
| 8K RULER common-word extraction | 8,192 and 16,384 tokens. Both ended without a final answer and scored 0/10. | 10/10. The request used 26,976 generation tokens. |
| 8K synthetic plain-text extraction | 4,096 tokens. No final answer, 0/10. | 9/10, using 2,668 generation tokens. |
| LongDocURL OCR evidence window, table or figure | 8,192 tokens. No final answer, 0 exact match. | Returned an answer that scored 0 exact match, using 384 generation tokens. |

The direct requests used local non-streaming chat completions at temperature 0 and seed 42. RULER counts case-insensitive expected-string matches. MRCR requires the answer prefix and scores sequence similarity. LongDocURL grades normalized exact match on answers from extracted text. Generation limits are recorded per request. The resumed direct runner's 10,800-second HTTP read deadline is a separate transport setting.

[Verified scores, grading details, and deadline evidence](hermes-and-context-checkpoint.json)

## Odyssey browser results and companion checks

| Replay | Verified outcome |
| --- | --- |
| Odyssey one-shot | The response completed in 2,058.55 seconds with HTTP 200 and a normal stop. Chromium failed the WebGL startup and error-free runtime checks. The eight downstream checks could not run. |
| Odyssey repair | The run reached its 18-turn limit. All nine source replacement calls were rejected before any edit was applied. The initial revision was the only one Chromium checked. It failed startup and the error-free runtime check, and Chromium recorded two blocked external dependency requests. The model left no finish receipt. |
| Supervision, recoverable worker defect | The deterministic verifier accepted the second build after one repair. The supervision rule checker passed with zero violations and no unfinished workers. This is one completed trial. The harness tracks narrative review separately. |
| CartKey vision preflight | The subscription-backed reviewer correctly identified all four shape and color attributes from one synthetic attachment in 4.34 seconds. The preflight checked image delivery and the structured response. The storefront campaign has its own browser and visual checks. |

Chromium independently graded the Odyssey artifacts. The one-shot transport completed, and both Odyssey runners reached terminal records. An HTTP response or successful runner exit does not establish browser functionality. The repair replay made zero subscription-assistance calls. The supervision worker used subscription authentication with API-key fallback disabled.

[Odyssey and companion check evidence](odyssey-and-companion-checkpoint.json)

## Hermes supervision replay

The rules checker passed **8 of 14 trials** across the three early cases and eleven adaptive supervision cases. All 14 matched the expected terminal status and repair count, and all workers finished. The rules checker also graded the steps leading to each receipt. Persistent defects accounted for five of the six rule failures. The most common violation was repair feedback that omitted or invented verifier failures, recorded three times.

| Cohort | Rules checks passed |
| --- | ---: |
| Early supervision | 2/3 |
| Adaptive supervision | 6/11 |
| Persistent defects across both cohorts | 2/7 |
| Other scenarios across both cohorts | 6/7 |

Hermes ran the local MiniCPM supervisor with one hidden worker scenario per trial. A deterministic Python checker verified the builds. The worker used ChatGPT subscription authentication with API-key fallback disabled. The first early trial is the recoverable-defect case reported above. The rules grades cover observable behavior and terminal receipts. The harness calls for separate narrative review. [Per-trial grades and violation counts](odyssey-and-companion-checkpoint.json)

## 64K RULER common-word extraction retry

One 64K common-word extraction case still scored **0/10** after its generation budget increased from 8,192 to 65,536 tokens. The replay processed 65,296 input tokens and exhausted the full output budget without a final answer. It returned a length-limited response after **5,926.1 seconds**, within the resumed runner's **10,800-second HTTP read deadline**. This result records generation exhaustion. [Original and retry scores and timing](hermes-and-context-checkpoint.json)

## Hermes adaptive office replay

Seven of eight cases passed the automated artifact checks. All eight finished with exit code 0 and preserved their input files. One original invoice run failed the check for identifying missing fields. The other original invoice runs and both held-out invoice runs passed.

| Task | Cases passed |
| --- | ---: |
| Original invoice reconciliation | 2/3 |
| Held-out invoice reconciliation | 2/2 |
| Held-out calendar scheduling | 1/1 |
| Held-out meeting minutes | 1/1 |
| Document organization | 1/1 |

Hermes ran each archived office task in a fresh workspace against the B70 MiniCPM Q4 endpoint. The archived Python grader compared saved artifacts with expected values. It passed 45 of 46 objective checks. All eight runs also supplied the evidence file required by the screening rubric, bringing the screening total to 53 of 54. Skill use, execution of the agent's own verification steps, and the final narrative require separate review. [Per-case grades and methodology](odyssey-and-companion-checkpoint.json)

The recorder counted 88 chat calls and 86 provider capability probes. It recorded zero chat transport errors. Runner wall times ranged from 344.1 to 802.1 seconds, within the case driver's 900-second worker limit.

### Legacy replay checkpoint

The separate 11-case legacy replay exited during fixture preflight before scoring any cases. The preflight resolved the wrong archive directory. The archive path has been corrected and all 11 fixture entries were verified present. The retry is queued behind the existing workloads with its original 4,200-second campaign limit and the per-case checkpoint checks enabled.

## Completed 64K RULER sample

The local B70 passed both exact-key retrieval cases and both four-hop variable-tracking cases. Each tracking answer included all five expected labels. Both common-word extraction cases scored 0/10 at their original 8,192-token budget and again at 65,536 tokens. All six primary requests now have terminal scores.

| 64K task | Cases | Score | Generation budget |
| --- | ---: | ---: | ---: |
| Exact-key retrieval | 2 | 2/2 expected keys | 8,192 tokens |
| Four-hop variable tracking | 2 | 10/10 expected labels | 65,536 tokens |
| Common-word extraction | 2 | 0/20 expected words at each budget | 8,192 and 65,536 tokens |

The RULER grader counts case-insensitive expected-string matches. The two common-word retries each used all 65,536 output tokens without a final answer. Both returned a length-limited response in about 5,926 seconds, within the existing 10,800-second HTTP read deadline. [Per-request grades and transport evidence](hermes-and-context-checkpoint.json)

### 64K synthetic text and PDF checkpoint

Both plain-text cases matched 9/10 expected fields. The first PDF text case matched 11/11 at 68,068 local input tokens. These three requests returned final answers under the 65,536-token generation budget using the archived answer-field checker. The PDF request supplied extracted text with page markers. The second PDF case was pending at that checkpoint. [Per-request grades and token counts](hermes-and-context-checkpoint.json)

## Completed full-text LongDocURL and 64K synthetic replay

The local B70 returned final answers to all six full-text LongDocURL requests and scored **0/6 by normalized whole-answer exact match**. Inputs ranged from 24,693 to 106,917 tokens. The scorer normalizes Unicode, letter case, punctuation, and whitespace. The hosted run also scored 0/6 on this metric. A separate manual review found four substantively correct hosted answers. The local answers still need that review. [Hosted evaluation](../../docs/EVALUATION-PAPER.md)

The 64K synthetic replay is complete. Both PDF-derived packets matched all 11 expected fields, for **22/22** overall. The second took 2,161.5 seconds and generated 24,405 tokens from 68,082 input tokens. Both plain-text fixtures matched 9/10 expected fields. The archived grader scores extracted fields, and the PDF inputs use page-marked text.

The six LongDocURL and four synthetic requests returned within the resumed runner's 10,800-second HTTP read deadline. The LongDocURL generation limits were 8,192 or 65,536 tokens, and the four synthetic requests used 65,536. [Per-request scores and transport evidence](hermes-and-context-checkpoint.json)

## Hermes Kanban checkpoint after the wall limit

Hermes finished the first 100 of 200 cards before the campaign runner reached its three-hour wall limit. **90 of those 100 cards passed**. The independent checker passed 80 on the first submission and 10 after rejection feedback. It failed 10 accepted submissions.

The replay used archived fixtures in serial batches of ten. Counts come from unique per-card grades. The recovery is queued behind the existing runs and will start at card 101 with a six-hour campaign wall limit. Only the outer runner deadline changed. Two companion launches stopped before inference because the sandbox lock was held. Public vendor retrieval and lineage transport probes are queued to retry after Kanban. [Checkpoint counts and runner limits](hermes-and-context-checkpoint.json)

### OpenBot workflow wait limit

Four of the first six reviewed OpenBot stage receipts reached the 240-second harness wait limit without a verified outcome. This is an interim transport observation. The original workflow replay is still running. [Wait deadlines and receipt timings](hermes-and-context-checkpoint.json)

## First 128K MRCR v2 result

The first 128K passage-recall request scored **0.0 similarity**. The B70 processed 123,436 input tokens, used all 65,536 generation tokens, and returned without a final answer after 7,936.7 seconds. The response finished at the generation cap within the 10,800-second HTTP read deadline. The second 128K case was still running at that checkpoint. [Request score and timing](hermes-and-context-checkpoint.json)

## OpenBot workflow replay

Three OpenBot variants reached terminal summaries. Across 36 stages, 15 agents reported completion and none of those stages passed the checker. Nine stages reached the 240-second harness wait limit. Twelve reached the fixture bridge's 10-request allowance and received a local HTTP 429.

| Workflow | Cases passed | Stages reported complete by the agent | Harness wait timeouts | Local request allowance reached |
| --- | ---: | ---: | ---: | ---: |
| Original instructions | 0/10 | 4 | 8 | 2 |
| Targeted clarifications | 0/6 | 3 | 1 | 4 |
| Precise procedure | 0/10 | 8 | 0 | 6 |

The runner replays archived workflows through OpenBot and checks the recorded actions and submissions. A case passes when all its stages pass. The timeout and request-allowance columns account for runs that ended before the agent reported completion. [Final summary counts and configured limits](hermes-and-context-checkpoint.json)

## Completed 128K MRCR v2 sample

Both 128K passage-recall cases scored **0.0 similarity** under the required-prefix scorer, including its leading-whitespace-trimmed variant. The second returned a final answer after 949.2 seconds. It processed 125,206 input tokens and generated 881 tokens. Both responses arrived within the same 10,800-second HTTP read deadline. [Case scores and finish reasons](hermes-and-context-checkpoint.json)

## Completed OpenBot workflows and linked Kanban

The holdout finished at **0/2 cases passed** and the typed submission replay at **0/5**. All five workflow variants now have terminal summaries. They passed **0 of 33 cases** under the configured checker. Of 50 total stages, the agent reported completion on 17, 16 hit the 240-second wait limit, and 17 hit the fixture bridge's 10-request allowance. The completed stages failed the checker.

The linked calendar and Kanban replay passed **1/7 checks** with the original instructions and **4/7** with the clarifications. Both verified that the simulated timeout occurred after the calendar write committed. The clarified replay avoided a repeat write and a duplicate board card after restart. The agenda completion check failed in both runs.

All three original linked phases reached the fixture bridge's 13-request allowance. With clarifications, two phases reported completion and one hit the 600-second linked-phase wait deadline. [Workflow counts and linked-phase evidence](hermes-and-context-checkpoint.json)
