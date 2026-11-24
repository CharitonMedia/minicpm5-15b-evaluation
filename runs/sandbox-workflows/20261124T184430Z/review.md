# Baseline review

The full first run completed 10 cases across 14 Hermes sessions and made 58 preview requests. All preview requests returned HTTP 200 and targeted MiniCPM5-15B-A2.5B. The only tools exposed were read_record, apply_action, check_expression, and submit_result. The run passed its isolation preflight. Two earlier setup attempts failed before model access and are excluded.

The automated grader passed 4 of 10 cases and 8 of 14 sessions. Its grade checks structured outputs and the mock action record. The pilot revealed several mismatches between the instructions and the exact scoring rules.

| Case | Observation |
| --- | --- |
| Inbox | The model classified every message correctly and staged only the two expected drafts. One draft implied an investigation was underway without evidence. Automated checks covered IDs and nonempty text. |
| Cross-app order | It computed the correct cost and flagged the missing price. It used the display name in the draft instead of the CRM ID. The draft prompt did not specify this representation. The fresh retry did not create a duplicate. |
| Recurring briefing | Both simulated runs passed. On the second run it raised only the new high-severity incident. |
| Knowledge recall | The write-stage field types and key were underspecified. The tool rejected invalid note values and the model later stored the two amounts under a generic key. The fresh read still recovered the revised amount and source. |
| Coding | It reproduced the arithmetic bug and independently checked the corrected expression. The tool rejected a file-edit attempt. The first prompt said to fix the expression. The follow-up explicitly requests a read-only repair proposal. |
| Calendar | It chose 16:15–16:45 UTC. The common availability ends at 16:00. The earliest open 30-minute interval is 15:30–16:00. The later mock cancellation passed. |
| Vendor research | It distinguished commercial from education pricing and left the unpublished figure null. It did not cite the quote-required page. The first prompt asked for a source for each figure, leaving null cases ambiguous. |
| Service diagnosis | It identified the configuration mismatch and cited the right two evidence records. |
| Invoice reconciliation | It returned the correct total, every missing field, and the correct citations. It also included empty missing-field lists and citations for complete rows. The first task did not say to omit those rows. |
| Content | It used the corrected date, time and venue, kept the weather condition, and omitted the proposed speaker. |

The clarification file reruns inbox, order, notes, arithmetic, vendor research and reconciliation using the same fixture records. Its scores should be reported separately. The sandbox uses simulated integrations, clock and note persistence. These scores do not measure live application integration, scheduling infrastructure, or Hermes' native memory implementation.
