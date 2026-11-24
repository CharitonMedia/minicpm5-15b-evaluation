# Implementation of protocol v0.1
Original protocol is preserved verbatim. It was a proposal, not an existing executable benchmark.
This implementation adds fixed synthetic fixtures and exact briefs. Office answer keys stay outside each model workspace.
All model-generated substantive outputs are produced through the installed Hermes CLI with the invited model.
User explicitly requested applicable skills; shared and bundled skills are available, with hashes logged.
Authoritative Reel persona was not located on LawLab. Installed SOUL is retained, so do not label these faithful Reel migration scores.
No output-token cap is added. Per-case wall-time and tool-iteration ceilings implement the proposal.
Task outcomes are scored from files and traces, not the model's assertions.
Private storage does not imply permission to publish. No automatic visibility change is configured.

The actual exposed tool schemas are preserved in metadata/tool-schemas.json. The twelve exposed tools include web_search and web_extract as well as terminal HTTP retrieval. No paid retrieval credentials were enabled.
A5 is an agent restart with explicit recorded conversation restoration, not a desktop UI resume. G6 here is the autonomous ordinary case; a separate combined fault-and-resume capstone variant remains outside this initial implementation.
The local recorder currently buffers provider SSE before forwarding it. Provider stream bytes are preserved, but time-to-first-token is unavailable and these timings must not be presented as interactive streaming latency.

Full repetitions use separate HOME directories as well as HERMES_HOME. This keeps tilde-based accesses away from the operator’s real credential home; this is environment isolation, not an OS filesystem sandbox. The earlier calibration pilot retains its original HOME behavior and is reported separately.
The driver enforces API-iteration and wall-time ceilings and reports actual tool-call counts; API iterations and tool-call counts are not assumed identical.

Wire inspection confirms the installed Hermes default sends max_tokens=65536. The harness adds no smaller output cap; this is not an unlimited-output claim.

The scored full batch runs in a read-only-host filesystem namespace with only its own task/profile/temp mounts writable. Shared skills remain available in the copied profile. Live Hermes/SSH/config folders and the operator provider configuration are hidden. Temporary files are retained under each run; this avoids cross-repetition /tmp collisions. The calibration pilot was not run inside this namespace and remains separate.
