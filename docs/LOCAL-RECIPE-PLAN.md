# Selecting a local MiniCPM5-15B-A2.5B recipe on LawLab

**Release-day protocol | December 2, 2026**

The first local comparison will use the publisher's final checkpoint and the same fixtures that exposed errors in the [hosted evaluation](EVALUATION-PAPER.md). The working candidates are a one-GPU quantized deployment for routine Hermes and OpenBot work, and a higher-headroom configuration for long documents. Each earns its place on the measured workloads.

## Release and runtime status

| Item | Verified status as of December 2 |
| --- | --- |
| llama.cpp model support | Merged November 29 at `e18d1b21505423004e48b85403e3c699407e97c1`. Build `b12847` includes the change. [PR 32644](https://github.com/ggml-org/llama.cpp/pull/32644) · [Build b12847](https://github.com/ggml-org/llama.cpp/releases/tag/b12847) |
| Native vLLM model support | Merged November 29 at `77b42a28490136bfc7743b2f2a09764b60b2e26d`. The published recipe covers a CUDA nightly and an H200 BF16 example. [PR 69127](https://github.com/vllm-project/vllm/pull/69127) · [vLLM recipe](https://recipes.vllm.ai/openbmb/MiniCPM5-15B-A2.5B) |
| Intel B70 specialized decode | The vLLM and companion kernel PRs were open at verification. The authors' measurements are a reason to test the paired revisions. LawLab performance remains to be measured. [vLLM PR 69784](https://github.com/vllm-project/vllm/pull/69784) · [Kernel PR 717](https://github.com/vllm-project/vllm-xpu-kernels/pull/717) |
| Final weights | The unauthenticated Hugging Face model APIs checked for BF16, INT4, GGUF, and the iOS GGUF returned 401. The publisher's app lists an LCO GGUF, and reports describe a Midtrain checkpoint. Access to the final general-purpose checkpoint was unverified. [OpenBMB model catalog](https://huggingface.co/openbmb) · [OpenBMB app](https://github.com/OpenBMB/MiniCPM-V-Apps) · [Midtrain report](https://ai-oriens.com/en/news/minicpm5-15b-a25b-modelscope-midtrain/) |

## 1. Identify the checkpoint and fix the reference

1. When the publisher exposes the final model, record its ID, immutable revision, license, shard hashes and sizes, tokenizer and chat-template hashes, model configuration, and any published quant or draft model revisions. Record the relationship between each quant and its BF16 source. The Midtrain checkpoint and iOS LCO variant have separate provenance and would be separate test conditions.
2. Pin each engine commit, dependencies, drivers, and any compiler or runtime patches. Check that the chosen wheel or binary contains the merge and can load the model. For posted quantizations, verify the architecture and tokenizer metadata against BF16. If conversion is needed, pin the converter and hash the resulting GGUF.
3. Establish a BF16 reference on a backend that can load the final checkpoint, using two available B70s if the installed XPU stack supports it or a CPU Transformers reference for short prompts if GPU BF16 is unavailable. Use the publisher's tokenizer and chat template. Compare prompt token IDs, BOS/EOS handling, next-token top-k where available, stop behavior, thinking on and off, and tool-call arguments and IDs. Compare reference and candidate greedy output on the same short prompts. Token divergence triggers inspection of the first difference and a check of the scored task.
4. Run a direct local API check before Hermes or OpenBot. Exercise streaming and non-streaming output, tool calls with streamed deltas, both thinking modes, and a structured JSON response. Capture what the client sent and what the server received. The hosted tests found both client-side clipping and gateway timeouts, so transport results are graded separately from answer quality.

## 2. Screen the candidates

LawLab inventory on December 2 showed two 32 GB-class Arc Pro B70s, a 24 GB-class Arc Pro B60, an RTX 3090 with 24 GiB, and an RTX 2080 Super with 8 GiB. Reserve only available devices and leave running workloads in place. Use isolated builds and a loopback endpoint. GPU count, precision, and engine are recorded for every row.

| Candidate | Initial test | Advance when |
| --- | --- | --- |
| llama.cpp on one B70 | Plain `Q4_K_M` GGUF, full GPU offload with a supported Intel backend. Try `Q8_0` for the precision comparison using the same backend and settings. | Stable 8K and 32K requests with correct output and tool behavior. |
| llama.cpp CUDA on the RTX 3090, when available | Run the same GGUFs and initial lengths. This gives a direct backend comparison with the B70 on identical weights. | Same gate. Keep per-card timing and memory results. |
| Standard vLLM XPU on one B70 | Use the highest supported precision that fits. Test a release-compatible INT4 or FP8 path only after the runtime reports the selected kernels and it passes the reference checks. | Verified XPU execution, correct output, and usable latency at one and four concurrent requests. |
| ARC Pro B60 | Screen the best B70 GGUF recipe at 8K and 32K. Record the offload split if the context needs host memory. | Correct output and enough memory headroom for routine use. |
| Two B70s | Use vLLM tensor parallelism or a supported llama.cpp split, with placement recorded. Start with full-precision or the highest-quality configuration that fits, then expand the context. | A clear advantage on a declared workload, such as a longer usable context or lower tail latency. |

Treat the 2080 Super as a footprint experiment only if there is a reason to serve MiniCPM on that card. A low-bit GGUF fitting on disk is an insufficient memory estimate. Log the actual device load, layer offload, cache allocation, and host paging.

For a conventional dense GQA KV layout, estimate bytes per sequence as `2 × layers × KV heads × head dimension × bytes per element × cached tokens`. Use the final checkpoint config and compare the estimate with the engine's logged allocation. Add weights, workspace, graph buffers, concurrent sequences, and an output reserve. Start with the default full-precision KV cache. Change cache precision or move layers off GPU only after measuring the baseline. Keep the same prompt and measure quality again at the longest affected length.

## 3. Reuse the evidence before tuning speed

| Workload | What every candidate sees | What the comparison records |
| --- | --- | --- |
| Routine tools | The fixed 20-card office holdout and five final-rule supervision cases, using archived states and verifier receipts. Use frozen worker artifacts for the initial replay. | Objective case score, first-pass completion, accepted and rejected state changes, exact tool schema behavior, and correct stop decisions. |
| Context retrieval and reasoning | Same synthetic plain-text and PDF-derived prompts at 64K, 128K, and 256K, plus the 8K baseline. Reuse the sampled RULER, MRCR, and LongDocURL fixtures after the smoke tests. Escalate one length at a time. | Prompt tokens actually received, exact IDs and page citations, chain labels, aggregates, raw MRCR score, whitespace-only diagnostic, budget exhaustion, and transport failures. |
| Routine documents | Eight Doc Tender label fixtures and the two filing-stamp variants. Keep the embedded-text and OCR evidence-page probes paired. | Required fields, source provenance, schema-valid errors, and formatting. Report full-document and evidence-page results independently. |
| Coding and browser checks | Use the same narrow coding and browser fixtures at the finalist stage. Inspect saved HTML, startup, and interaction evidence. | Completed artifacts, deterministic checks, elapsed time, and missing review. Any Sol visual review is a separately declared condition with the same input screenshots across finalists. |

Keep a request budget matching the hosted runs for the first matched long-context pass. Then run focused A/B tests on the word-frequency and broad PDF failures with thinking off, the hosted thinking allowance, and a larger thinking allowance where supported. Change one parameter per comparison. Reuse source positions and matched distractors. Preserve the 8,192- and 12,288-token outcomes so a successful retry has a clear baseline.

For the two finalists, use additional frozen samples with target positions balanced across the start, middle, and end. Test each at the verified long-context bands before making a claim about effective context. Attempt 512K only if the final configuration and measured memory headroom permit it, with an output reserve and the same evidence-position checks. An advertised or accepted context length is recorded independently from the highest length that meets the workload's scoring criteria.

## 4. Measure and choose

For each surviving recipe, do one warm-up and three timed runs, starting at one concurrent request, then four and eight if the service use warrants it. Keep the cold-prefix and warm-prefix measurements separate. Time prefill or time to first token, decode tokens per second, total latency to a usable answer, and aggregate throughput. Log peak GPU and host memory, completion versus reasoning tokens, cache reuse, and every disconnect, truncation, or out-of-memory result. For finalists, collect at least 30 completed requests per selected concurrency when reporting p95, and show the sample count with the statistic.

Tune the prefill batch and microbatch in llama.cpp or the batched-token budget and chunked prefill in vLLM only after the baseline. Use an identical request mix and change one setting at a time. Compare the default KV cache with a supported 8-bit cache on memory-bound runs before trying a smaller cache. At the long-context tier, rerun source-ID and page-citation probes after each cache, split, or offload change.

Use the BF16 result as the local quality reference. As initial selection criteria, require clean completion of the protocol and tool smoke tests and no new wrong-state changes, false completion claims, or wrong controlling record IDs on the critical replay cases. Report any quality regression from BF16 separately, including when the same issue occurred on the hosted preview. A long-document recipe earns a context tier only after the expected source IDs and page citations survive at that tier. If none meets a criterion, record the unresolved case and the highest verified tier.

First select the lowest measured latency to a correct answer among candidates suitable for routine agent work. For long documents, select by the highest verified context tier, then correctness at that tier and time to a usable answer. Use the simpler single-card deployment when quality and performance are comparable. Keep the exact engine, checkpoint revision and hash, quantization, cache dtype, context, output reserve, thinking mode, device placement, and benchmark summary with each selected recipe.

## Optional acceleration after the baseline

Compare ordinary XPU decode with the paired B70 monokernel and graph implementation at the same precision, tensor parallelism, prompt, and live request counts. Record time per output token and total latency. The upstream measurements used specific XPU and kernel commits, so reproduce the conditions before attributing a difference to the monokernel. [B70 implementation and benchmark conditions](https://github.com/vllm-project/vllm/pull/69784)

Test DSpark only with a draft model matched to the final target. Compare with plain decoding at the same weight and KV precision. Record draft acceptance, peak memory, and whether the same prompts retain their tool, citation, and answer scores. Keep the faster path only where end-to-end results improve. [llama.cpp model and DSpark validation](https://github.com/ggml-org/llama.cpp/pull/32644) · [vLLM model and DSpark validation](https://github.com/vllm-project/vllm/pull/69127)
