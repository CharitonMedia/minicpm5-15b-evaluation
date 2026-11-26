# Synthetic server-log triage

Both harnesses received the same five synthetic logs, prompt and independent rubric. Production systems and production logs were outside the test scope.

| Harness | Incidents found | False alarms | Duplicates | Invalid citations | Verified |
|---|---:|---:|---:|---:|---|
| hermes | 3/3 | 1 | 0 | 0 | Fail |
| openbot | 3/3 | 1 | 0 | 0 | Fail |

## hermes

- **edge-gateway**, ongoing from 14:08:14 UTC. Export jobs via /export/job returned 503 from report-exporter backend; report-exporter artifact-write failed for jobs x-42, x-43 and x-44. **Evidence** G05, G06, G07, G11, G14.
- **report-exporter**, ongoing from 14:08:14 UTC. report-exporter jobs failed to write artifacts to archive-store (write_denied); writer probe failed and state=unavailable at window end. **Evidence** W03, W04, W06, W09, W10.
- **search-api**, recovered from 14:11:07 UTC. search-api returned 503 and was not_ready during a planned index refresh; queries recovered after the index reopened. Recovery verified at 14:13:02 UTC. **Evidence** S04, S05, S06, S07.
- **volume-backup**, unknown from 14:16:42 UTC. volume snapshot run vol-812 failed (target_did_not_acknowledge); retry was pending but outcome was not observed and coverage gap remains. **Evidence** B03, B04, B05, B06, C02, C05.

[Independent checks](pilot/hermes/evaluation.json) · [Broker and submission evidence](pilot/hermes/grade.json)

## openbot

- **edge-gateway**, unknown from 14:08:14 UTC. Export job submissions (x-42, x-43, x-44) returned 503 from the report-exporter backend, so export jobs could not be accepted. **Evidence** G05, G06, G07, G11, G14, G08, G12.
- **report-exporter**, ongoing from 14:08:14 UTC. Export jobs x-42, x-43 and x-44 failed artifact-write with write_denied on archive-store and the writer probe ended unavailable. **Evidence** W03, W04, W06, W09, W10.
- **search-api**, recovered from 14:11:07 UTC. Search API returned 503 and reported not_ready during an index refresh, briefly unavailable before readiness returned. Recovery verified at 14:12:54 UTC. **Evidence** S04, S05, S06, S07, S10.
- **volume-backup**, unknown from 14:16:42 UTC. Volume snapshot vol-812 failed with target_did_not_acknowledge and no subsequent outcome was observed due to a coverage gap. **Evidence** B03, B04, B05, B06, C02, C05.

[Independent checks](pilot/openbot/evaluation.json) · [Broker and submission evidence](pilot/openbot/grade.json)

The independent evaluation accepts alternate supporting lines and impact wording. It checks incident identity, exact timing, status, root cause and citations. The broker grade preserves the original submission and its strict example comparison.

[Protocol and fixture map](PROTOCOL.md)
