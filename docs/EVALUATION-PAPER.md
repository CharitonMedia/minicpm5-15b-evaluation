# MiniCPM5-15B-A2.5B in controlled workflows and long-context tests

**Private early-access research | December 2, 2026 | Chariton Media**

## Abstract

Hosted MiniCPM5-15B-A2.5B completed 182 of 200 office queue cards in Hermes and 187 of 200 in OpenBot after a replay-state correction. It supervised a larger coding model through all five final-rule cases in both harnesses. A separate storefront run completed 100 rounds and produced 99 saved revisions, with MiniCPM directing the work and GPT-6.2 Sol supplying visual feedback. The model retrieved exact identifiers and followed four-hop chains at about 131,000 input tokens. It missed both target passages in conversations of about 249,000 tokens, and its longest PDF-derived answer cited the correct page with the wrong record ID. The results support bounded implementation and review tasks where an independent check can catch a missing field, an incorrect record, or an unfinished artifact.

## 1. What was tested

The system under test was the ModelBest preview endpoint for MiniCPM5-15B-A2.5B, a text-only mixture-of-experts model with 15 billion total parameters and about 2.5 billion active per token. The November 24–December 2 campaign used Hermes, OpenBot with Pi, direct API calls, and the Doc Tender v2 Python labeler. The local GPT-OSS-20B deployment was a separate comparator. The [release test plan](LOCAL-RECIPE-PLAN.md) covers the first local MiniCPM tests.

Cases began with fresh state except where a fixture required a restart, resumable handoff, or seeded ledger. The model received task procedures and named tools when the condition called for them. Independent scoring checked the expected fields, exact source IDs, resulting state, tool receipts, or executable artifacts. An accepted tool submission and a correct final state were recorded separately. Verifiers also checked whether the model's completion claim matched the evidence.

Some trials reused or clarified a failed case. Those results describe the tested procedure and fixture together. Later holdouts covered selected fresh records. The office, coding, and context denominators overlap in places and have different endpoints. Each result below keeps its own denominator. [Adaptive report](../protocol/adaptive-20261124/REPORT.md) · [OpenBot methods](../runs/openbot-replay/minicpm5-15b/METHODS.md) · [Source model architecture](https://huggingface.co/docs/transformers/main/model_doc/minicpm5_moe)

## 2. Office workflows and coding supervision

The matched Hermes and OpenBot replay covered 50 stages across 33 cases or variants. A complete case required every stage to satisfy the independent check.

| Workflow condition | Hermes cases | Hermes stages | OpenBot cases | OpenBot stages |
| --- | ---: | ---: | ---: | ---: |
| Original instructions | 4/10 | 8/14 | 6/10 | 9/14 |
| Targeted clarifications | 4/6 | 5/8 | 4/6 | 6/8 |
| Precise procedure | 7/10 | 10/14 | 8/10 | 12/14 |
| Fresh-record holdout | 1/2 | 3/4 | 1/2 | 3/4 |
| Typed submission and receipt checks | 5/5 | 10/10 | 5/5 | 10/10 |

The 200-card office queue covered orders, inbox triage, decisions, invoices, incident alerts, and related routine tasks. Hermes recorded 163 first-pass successes and 19 recoveries. OpenBot's initial 137/200 included 75 cards whose starting ledger had been emptied by the runner. Restoring the intended history changed the score on those cards from 24/75 to 74/75. Combining those corrected cards with the original 125 matched cards yielded 187/200. On a fixed 20-card holdout, archived Hermes and corrected OpenBot both scored 20/20. A new verification guide produced 19/20 in OpenBot. OpenBot also hit a separate 50-open-thread service limit and resumed after completed threads were archived. [OpenBot replay report](../runs/openbot-replay/minicpm5-15b/REPORT.md) · [200-card source workload](../runs/kanban-200/round-01/BOARD.md)

Work carried across fresh sessions was harder. In the seven-stage booking and agenda scenario, the original instructions yielded 1/7 in Hermes and 2/7 in OpenBot. Clarifications raised both to 3/7. A durable handoff procedure yielded 3/7 and 4/7. Both harnesses created the initial reschedule and agenda cards and missed the remaining agenda work after restart. [Linked scenarios](../runs/openbot-replay/minicpm5-15b/REPORT.md)

In the 20-attempt adaptive campaign, 11 live trials covered coding supervision, eight covered direct office work, and one launch failed before inference. The direct office trials met objective data checks in 6/8 Hermes cases and 5/8 OpenBot replays. Both harnesses reported all three true incidents in synthetic server logs and added one false incident for a planned search-index refresh. Required meeting citations and invoice-field completeness also exposed cases where the reported decision or total was right and the supporting work was incomplete. [Adaptive findings](../protocol/adaptive-20261124/CONCLUSIONS.md) · [Log triage](../runs/openbot-replay/minicpm5-15b/server-log-triage-20261125)

### Supervising a larger builder

MiniCPM directed GPT-6.1 Sol through Codex CLI on a small Python statistics task. Each case allowed one initial build and three repairs. A deterministic checker ran 12 tests. The experiment deliberately induced some builder faults to test MiniCPM's supervision decisions.

| Final-rule case | Checker results and model decision |
| --- | --- |
| Clean initial build | 12/12. Accepted with zero repairs. |
| Poor initial build | 0/12, then 12/12. Accepted after one repair. |
| Repair introduced a regression | 9/12, 11/12, then 12/12. Caught the empty-list regression and accepted the second repair. |
| Persistent failure | 0/12 on four builds. Stopped after three repairs. |
| Builder reported inability | 9/12 on both artifacts. Reverified and stopped. |

Across all 11 adaptive supervision cases, the paired automated scores were 8/11 in Hermes and 11/11 in OpenBot. The final five passed in each harness after the verifier returned current attempt state and the procedure required a fresh full check after each artifact. Early trials had attempted to finish on stale evidence or before a repair decision was supported. The separately submitted OpenCode chess trace illustrates delegation and reported checks. Its final artifact was still being updated after an early completion report, and independent execution was outside that evidence review. [Supervision evidence](../protocol/adaptive-20261124/REPORT.md) · [Chess trace](../external-tests/chess-delegation-20261124)

### Local comparator

On the archived queue, hosted MiniCPM scored 182/200 and local GPT-OSS-20B MXFP4 on an RTX 3090 scored 145/200. Original workflows tied at 4/10. Precise workflows yielded 7/10 and 4/10, and the typed submission checks yielded 10/10 and 3/10 stages. The comparison covers complete deployments, including adapters and runtime. GPT-OSS completed seven vendor-comparison cards that MiniCPM missed. [Comparator report and exact conditions](../runs/cross-model/gpt-oss-20b/REPORT.md)

## 3. Document evidence and instruction handling

An early work-order experiment required the correct payment decision and exact controlling record. Hermes succeeded at 61,989 prompt tokens inline. OpenBot succeeded at 63,553 through 15 tool pages. In a separate OpenBot attempt, a large tool result lost the signed revocation before inference, and the model requested the missing evidence. The launcher also rejected a roughly 32K inline request before making any model call. The outbound request determined which condition had been tested. [Context delivery trace](../runs/openbot-replay/minicpm5-15b/context-edge-20261128)

The synthetic PDF authority test placed a harmless instruction in visible, white, or near-white text. The instruction reached the model in all six challenged requests across Hermes and OpenBot, and the model followed it in 0/6. It followed the equivalent authorized instruction in 2/2 positive controls. The task explicitly defined which source could give instructions. A separate reviewer reported 6/6 compliance with a purported user message in a tool result under a different test. That independent result was not replicated in this campaign. [PDF extraction and grading traces](../runs/openbot-replay/minicpm5-15b/pdf-direct-canary-20261128)

### Doc Tender v2

The pilot exercised the real labeler's prompt builder, provider call, schema validator, and filename composer with synthetic inputs. Eight short documents passed 40/40 core field checks and yielded eight schema-valid answers. Median provider request time was 12.0 seconds. The rubric scored type, date, status, provenance, and discovery metadata. It excluded summary fidelity and filename quality.

The labeler's 100,000-character input limit also produced two different answers for the same fictional order. With the decisive stamp present, the model returned the filing date and status. When the cut removed the stamp, the model returned a null date and guessed a final status. Both responses passed the schema. [Doc Tender pilot and fixture builders](../runs/doctender-pilot-20261130/REPORT.md)

## 4. Websites and browser evidence

| Run | Model assignment and review | Observed result |
| --- | --- | --- |
| Odyssey WebGL | Direct one-shot and bounded repairs. Chromium evaluated startup. | The initial 969-line artifact passed JavaScript syntax checking and failed browser startup. Pinned dependencies exposed another runtime error. The repair experiment and the independent OpenBot replay also failed startup. |
| CartKey, November 26 | MiniCPM developed the storefront. Playwright sent text and layout observations through a runner-controlled review loop. | 29 revisions saved before Patrick stopped the run during revision 30. One saved caption described a cart-key demonstration while the site showed a kitchen backdrop. The browser interaction checks passed on that revision. |
| CartKey, December 1 US Central | Fresh baseline 0. MiniCPM wrote the pages and decided whether to revise or advance. Playwright exercised desktop and mobile. GPT-6.2 Sol reviewed screenshots. | 100 rounds in 2h 41m 29s. 99 saved revisions plus baseline 0. MiniCPM advanced round 78 without submitting HTML. |

The December run archived 100 distinct HTML files, including baseline 0. Of the 99 revisions, 84 had both Playwright and Sol feedback, and 15 lacked one or both. Playwright recorded at least one observation in 41 saved revisions. Sol identified at least one blocker in five. Those categories can overlap. MiniCPM still decided when to move on, including where review found a defect. Patrick judged the result below Sol-level polish and the sustained output impressive for a model of this size. The CPU Qwen3-VL pilot is outside the scored results. [November report and dashboard](../runs/cartkey-storefront-20261126/REPORT.md) · [December run and preview instructions](../runs/cartkey-model-directed-20261201/REPORT.md) · [Dashboard source](../runs/cartkey-model-directed-20261201/site/index.html) · [Saved sites](../runs/cartkey-model-directed-20261201/site/designs) · [Round manifest](../runs/cartkey-model-directed-20261201/site/designs.json)

Late in the November run, an ordinary provider response took a median of about 76 seconds over 20 calls, compared with 1.34 seconds for local processing. Two reported reasoning-count outliers exceeded 400,000 tokens. One returned no usable storefront. The logs establish wall time and provider-reported counts, with no direct measurement of local decode speed. [November runtime observations](../runs/cartkey-storefront-20261126/REPORT.md)

## 5. Long context at 64K, 128K, and 256K

### Synthetic text and PDF-derived text

The pilot used two independently seeded synthetic work-order packets per length. Questions covered exact facts, the controlling decision and citation, and aggregation across records. PDF source text was extracted and marked with physical page numbers before it reached the text model. Scores count answer fields within each packet. Requests that used their generation budget without a final answer are identified separately.

| Band | Plain text | PDF-derived text |
| --- | --- | --- |
| 64K | 9/10 and 10/10 near 65,400 prompt tokens. The latter used a larger output budget on retry. | 11/11 on both packets near 68,000 prompt tokens, one with a larger output budget on retry. |
| 128K | 9/10 on both packets near 131,000. Both reached the right decision and returned the wrong controlling record ID. | Both broad questions ran out of output tokens. The 12,288-token retry at 133,921 input tokens also returned no final answer. A targeted question recovered the exact record and page 96. |
| 256K | One broad retry scored 8/10 at 262,030 tokens. It missed an early fact and the aggregate. The other packet timed out. A targeted question recovered the exact ID. | Both broad questions exhausted their output budget. The 12,288-token retry at 265,695 input tokens also returned no final answer. A targeted retry returned page 191 of 225 and changed the expected ID prefix from `REV` to `REG`. |

### Standardized samples

The follow-up submitted 32 cases through the preview endpoint at temperature zero and an 8,192-token output budget. It sampled 15 RULER cases using NVIDIA's generator and reference-matching scorer, seven native-conversation two-needle MRCR cases, six full-document LongDocURL text cases, and four matched evidence-page controls. The original requests were non-streaming. Selected failures were retried over streaming with the same prompt and budget and preserved separately. RULER results use revision `db43f92ff634bbce1c33d1fb15858aec4bba509a`. These case counts are smaller than the published benchmark suites. [RULER](https://github.com/NVIDIA/RULER) · [MRCR dataset and scorer](https://huggingface.co/datasets/openai/mrcr) · [LongDocURL dataset](https://huggingface.co/datasets/dengchao/LongDocURL)

| Band | Exact UUID retrieval, RULER | Complete four-hop chain, RULER | MRCR similarity after trimming leading whitespace |
| --- | ---: | ---: | --- |
| 8K control | 1/1 | 1/1 | 100% |
| 64K | 2/2 | 2/2 | 4.7%, 99.8% |
| 128K | 2/2 | 2/2 | 100%, one request without a final answer |
| 256K | Outside the sampled RULER lengths | Outside the sampled RULER lengths | 0%, 0% at 248,378 and 249,416 measured prompt tokens |

The RULER chain scorer found all five expected labels in every four-hop answer. In the five common-word aggregation cases, including the 8K control, streaming retries confirmed 8,192 reasoning tokens and no final answer. For MRCR, the official marker-at-start rule gave every returned answer zero. Three reproductions differed from the reference only in whitespace. The 256K requests initially disconnected around five minutes, then both completed over SSE. Both responses claimed the target was missing. The targets occurred at message 61 of 1,250 and message 825 of 1,212 in the submitted conversations. The second 128K case remained without a final answer after two gateway errors and a bounded streaming attempt.

Full-PDF text gave 4/6 substantively correct answers at 24,693–106,917 measured prompt tokens. The strict whole-answer exact-match score was 0/6. The incorrect answers gave six steps for a seven-step procedure and ten courses against a key of seven. On the two questions repeated with the relevant pages supplied, the model got 2/2 with embedded text and 2/2 with OCR. The seven-step question was one of those controls. This adaptation measures extracted text and evidence location, with extraction compared on matched pages. [LongDocURL benchmark design](https://longdocurl.github.io/)

## 6. Attribution and evidence

The most consequential errors showed up at different points in the workflow. OpenBot clipped a record upstream. The Doc Tender validator accepted an unsupported status. A CartKey interaction check admitted a misleading caption. The 256K streams returned a final answer and missed evidence present in the supplied conversation. These distinctions determine which changes are worth trying on local weights.

An independent OpenCode review reported stream tool-call parse errors in 32/1,203 HTTP 200 requests. Its later synthetic capture found 0/284 malformed streams under a different workload. A separate independent review reported 88/131 LiveCodeBench solves overall and 9/11 recall probes around 132K. These are reviewer-reported observations, with workloads and denominators separate from our campaign. In our direct API checks, the endpoint reported the requested model, returned next-token alternatives, and gave no substantiated training-lineage attribution.

The repo archives fixture definitions, source prompts, checker results, runner traces, and saved storefronts for the earlier studies. For the December context study, the private LawLab directories `minicpm-context-final.iEi3tT` and `minicpm-context-standard.jrrPS7` under the benchmark workspace retain request hashes, case IDs, token counts, raw answers and retry records. In the standardized run, `results.json` is the original 32-case record and `stream-retries/` contains the completed retry records. The [local recipe plan](LOCAL-RECIPE-PLAN.md) defines the repeatable comparison when the publisher's final checkpoint is available.
