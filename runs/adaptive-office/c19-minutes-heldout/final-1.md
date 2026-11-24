All tasks complete. Here's the summary:

## Status: Complete

### Skill used
`document-to-action-items` — loaded and followed. Its procedure for extracting obligations, deadlines, and tasks from documents, preserving unknown fields as unresolved, and separating decisions from proposals was applied.

### Output paths
- `outputs/minutes.md` — 724 bytes, 4 sections (Decisions, Actions, Proposals, Unresolved Items)
- `outputs/actions.csv` — 5 lines (header + 4 actions), columns: action,owner,deadline,status
- `outputs/decisions.json` — valid JSON with correct types
- `outputs/evidence.json` — 6 checks recorded

### Checks executed and outcomes
1. **minutes.md content** — Passed. Contains all required sections. Decisions: pilot approved, $450 cap replacing $700, start date not set. Actions include corrected ownership (Ada for access review). Proposal: buy twelve seats, no purchase authorized. Unresolved: training guide owner/deadline unknown, start date unknown, next meeting unconfirmed.
2. **actions.csv content** — Passed. Header correct. 4 action rows. Training guide has blank owner and deadline with status "unresolved".
3. **decisions.json field types** — Passed. approved_budget=450 (number), pilot_start_date=null, purchase_authorized=false, next_meeting_confirmed=false.
4. **File hashes** — Passed. All 4 files hashed; source meeting.txt hash recorded.
5. **minutes.md section headers** — Passed. Found: Decisions, Actions, Proposals, Unresolved Items.
6. **actions.csv header and line count** — Passed. Header: action,owner,deadline,status. 5 lines.

### Missing information or remaining problems
- Training guide owner: unknown (left blank)
- Training guide deadline: unknown (left blank)
- Pilot start date: not set (null in decisions.json)
- Next meeting: suggested 2026-12-07 09:30 America/Chicago but not confirmed (false in decisions.json)
- No blocking issues. All source data preserved; no invented values.