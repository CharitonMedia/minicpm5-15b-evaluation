# Replay methods and coverage

This private replay compares hosted MiniCPM5-15B-A2.5B, the original supervisor, with locally served GPT-OSS-20B. The comparison model uses a pinned MXFP4 GGUF on LawLab’s RTX 3090. The pinned weights and local routing are recorded in [freeze.json](freeze.json) and [start-oss-server.sh](start-oss-server.sh).

| Family | Replayed units | What is held fixed |
|---|---:|---|
| Synthetic Hermes workflows | 50 stages across 33 multi-variant cases | Archived task fixtures, prompts, applicable skill, tool contracts, and check expectations |
| Serial Kanban | 200 cards | Frozen ordered board, mock state, submission guard, and grader |
| Linked Kanban | 2 conditions | Archived wording, seeded board, simulated timeout and agent restart, and seven checks |
| Codex supervision | 14 live conditions | Original rules by version, worker model and fault schedules, independent checks and repair cutoff |
| Office transfer | 8 live conditions | Earlier grader versions, inputs, task wording, and archived read-only local skills when available |
| Legacy evaluations | 11 previously executed cases | Prompts, fixtures, and original mechanical rubric |
| Odyssey | 2 conditions | One-shot prompt, original failed artifact for the repair condition, and its repair/test contract |
| Public retrieval and API provenance probes | 2 diagnostic families | Original prompts and tool restrictions. A live website may change with time |

The recorded office launch with zero model requests and other archived transport/preflight failures are infrastructure cases. The separately user-run OpenCode chess trace is incomplete and outside the mechanically replayable battery. The one-shot Odyssey startup receipt and expanded Chromium checks answer different questions. Both are retained. The original MiniCPM repair needed a deferred Sol advice replay because the gate blocked advice at the repair cutoff. The comparison gate allows advice at that point under the original patch budget. Consultation outcomes after exhausting the budget therefore need this context.

The replay transmits the default JSON Schema behavior explicitly to llama.cpp. The original tools and their requested argument structure stay the same. The negative and corrected transport probes are retained. Filesystem-capable cases run with task-only mounts and a single inference relay. The legacy creative pilot’s original tool menu remains visible, with outbound network disabled. Its archived scored attempt recorded zero web calls. The model's public vendor test has a separate read-only domain-restricted tool.

Each test has its own episode. Worker outputs in live delegation can vary, so a pair requires a calibrated fault to compare outcomes. Evaluation compares rule-following and objective outcomes. Token usage, response time, and quantization cannot be separated from runtime and provider choices in this design. Scores from one comparator establish transfer only within this battery.

Model routing and isolation changes are recorded alongside the run. The existing private-only publisher verifies repository visibility before syncing.
