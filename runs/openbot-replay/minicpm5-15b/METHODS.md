# OpenBot replay methods

This test uses the OpenBot development instance on LawLab and its Pi 1.6.1 runtime. The dedicated agent is MiniCPM 15B Benchmark. A loopback provider route uses the same MiniCPM5-15B-A2.5B ModelBest endpoint as the archived Hermes tests. The endpoint credential stays in the existing harness configuration.

The paired tests reuse the original synthetic inputs, exact task wording, MCP argument schemas, broker rules, and deterministic grader. The five workflow variants cover 50 stages. The linked Kanban adds both three-phase variants and their persisted mock board. The serial 200-card queue uses the archived card list and order.

Pi discovers external MCP tools on demand. Each task first warms the single benchmark MCP server through Pi's native tool search. That setup does not invoke the model or use its scored request allowance. The bridge maps Pi's MCP tool names to the original names. OpenBot dispatches the actual tool calls and returns their results to the model. A fresh OpenBot task resets conversation state. The linked board alone retains its archived mock state between phases.

The provider bridge forwards only the current benchmark prompt, a short OpenBot/Pi role, and the subsequent benchmark messages. It excludes personal context and unrelated built-in tools. This release of OpenBot cannot confine Pi processes on Linux. The benchmark therefore filters the tools sent to the model, rejects calls outside the fixture contract, scopes the synthetic MCP server to this agent, and disables computer use, memory and backup models for the agent. No benchmark turn can request a host file or shell tool. This compares OpenBot's turn and tool execution under the same limited tool contract. It does not measure a stock install with all built-in or personal tools enabled.

The mock-only transport checks are outside the scored replay. The first live transport attempt was blocked because the provider bridge misread OpenBot's structured message content. The corrected live smoke test passed with four real model requests and four fixtured tool calls. Its ledger is under [preflight/smoke](preflight/smoke).
