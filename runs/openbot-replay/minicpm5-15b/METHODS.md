# OpenBot replay methods

This test uses the OpenBot development instance on LawLab and its Pi 1.6.1 runtime. The dedicated agent is MiniCPM 15B Benchmark. A loopback provider route uses the same MiniCPM5-15B-A2.5B ModelBest endpoint as the archived Hermes tests. The endpoint credential stays in the existing harness configuration.

The paired tests reuse the original synthetic inputs, exact task wording, MCP argument schemas, broker rules, and deterministic grader. The five workflow variants cover 50 stages. The linked Kanban adds both three-phase variants and their persisted mock board. The serial 200-card queue uses the archived card list and order.

Pi discovers external MCP tools on demand. Each task first warms the single benchmark MCP server through Pi's native tool search. That setup does not invoke the model or use its scored request allowance. The bridge maps Pi's MCP tool names to the original names. OpenBot dispatches the actual tool calls and returns their results to the model. A fresh OpenBot task resets conversation state. The linked board alone retains its archived mock state between phases.

The provider bridge forwards only the current benchmark prompt, a short OpenBot/Pi role, and the subsequent benchmark messages. It excludes personal context and unrelated built-in tools. This release of OpenBot cannot confine Pi processes on Linux. The benchmark therefore filters the tools sent to the model, rejects calls outside the fixture contract, scopes the synthetic MCP server to this agent, and disables computer use, memory and backup models for the agent. No benchmark turn can request a host file or shell tool. This compares OpenBot's turn and tool execution under the same limited tool contract. It does not measure a stock install with all built-in or personal tools enabled.

The mock-only transport checks are outside the scored replay. The first live transport attempt was blocked because the provider bridge misread OpenBot's structured message content. The corrected live smoke test passed with four real model requests and four fixtured tool calls. Its ledger is under [preflight/smoke](preflight/smoke).

## Extension cases

The serial workflow and Kanban run is followed by the archived adaptive office and coding-supervision cycles and both Odyssey tests. The office cases use the original inputs and graders. File operations and foreground commands run through limited MCP tools in an isolated Bubblewrap namespace on LawLab. Inputs are mounted read-only and network access is disabled. The two office skills actually used in the archived cases are available with their original text. The historical host work path is rewritten to /work. These changes keep the task and grade fixed while adapting OpenBot's file access and skill catalog.

Coding supervision keeps the archived scenarios, rules, request allowance, and subscription-only Codex worker. It uses the same mechanical verification and calibration. Odyssey one-shot forwards the original narrow single-message generation request through the bot, disables executable tools, and uses the independent Chromium verifier. The repair run uses the original artifact, fault conditions and bounded repair tools. The original repair instructions precede the challenge text in OpenBot's user message. The 11 earlier graded episodes also run through the file sandbox with the archived prompts and graders. The idempotency scenario uses a writable synthetic copy of its mock service state. The live public vendor page and backend API provenance probes are separate because they tested the provider or a changing website.

The first serial OpenBot phase uses the custom provider's 16,384-token generation allowance. The archived Hermes synthetic workflow requests use 65,536. The paired scores retain the provider finish reasons so a length-limited turn can be identified. Across the 50 workflow stages, 219 OpenBot responses recorded a normal stop or a tool call. None recorded a length stop, and the longest reported completion was 6,188 tokens. The extension uses the Hermes allowance, while the Odyssey tests have no client generation cap.

OpenBot paused at its 50-open-thread limit before the seventh submission-feedback stage started. The runner archived completed benchmark threads and retried that stage. Archived tasks retain their chat history, and the original transport failure is kept under that suite's infrastructure attempts. The runner archives each finished task after saving its result.

The first linked Kanban replay used the generic 240-second turn wait. Its third phase reached that limit. The replay retains the attempt as debugging evidence and schedules a fresh run at the archived Hermes limit of 600 seconds per phase. The comparison excludes any linked result that reached the shorter wait.

## Open-thread limit and resuming the board

Save each grade and its evidence before moving to the next card. Each card starts a fresh thread for isolation. Archive its thread after completion so the transcript stays available and the slot is freed. Before a launch, the runner checks the agent's open-thread count and archives completed, inactive benchmark threads when it reaches 40. That leaves ten slots below OpenBot's limit.

On a restart, take the next ungraded card from the saved board. Keep thread-limit errors as infrastructure evidence. OpenBot first stopped at K041 after 40 graded cards. The recovery archived 50 finished benchmark threads and preserved all prior grades and the three failed launch receipts.

## Kanban starting-history correction

The original 200-card OpenBot replay omitted card-level seed history. The Hermes worker loaded it from the same card fixture. The affected 75 results are retained as recorded infrastructure evidence. The original replay remains matched on the 125 cards with no seed history. The runner now loads card-specific starting history. The [verification experiment](kanban-verification/PROTOCOL.md) restores it for both arms and compares the original instructions with an added verification guide.
