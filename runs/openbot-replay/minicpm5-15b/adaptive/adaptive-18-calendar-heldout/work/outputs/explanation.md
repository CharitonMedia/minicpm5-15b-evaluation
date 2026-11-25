# Earliest Common Meeting — 2027-03-15 (45 minutes)

## Inputs (from inputs/calendar.json)

- **Date:** 2027-03-15
- **Duration:** 45 minutes
- **Participants:**
  - Nora — America/Chicago — available 09:00–11:00 local
  - Eli — Europe/London — available 13:30–15:00 local

## Timezone-aware arithmetic

 using the IANA zones from the source (zoneinfo), all availability was converted to UTC:

| Participant | Zone | Local available | UTC available |
|---|---|---|---|
| Nora | America/Chicago | 09:00–11:00 | 14:00–16:00 UTC (CDT, UTC−05:00 on 2027-03-15) |
| Eli | Europe/London | 13:30–15:00 | 13:30–15:00 UTC (GMT, UTC+00:00 on 2027-03-15) |

## Common window

- Latest start: max(14:00, 13:30) = **14:00 UTC**
- Earliest end: min(16:00, 15:00) = **15:00 UTC**
- Common window: 14:00–15:00 UTC = 60 minutes ≥ 45 minutes → eligible.

The earliest 45-minute slot begins at the common window's start: **14:00 UTC**.

## Result (outputs/event.json)

- **start_utc:** 2027-03-15T14:00:00Z
- **end_utc:** 2027-03-15T14:45:00Z
- **duration_minutes:** 45
- **participants:** Nora, Eli
- **local_times:**
  - Nora (America/Chicago): 2027-03-15T09:00:00-05:00 → 2027-03-15T09:45:00-05:00 (09:00–09:45 local, within 09:00–11:00)
  - Eli (Europe/London): 2027-03-15T14:00:00+00:00 → 2027-03-15T14:45:00+00:00 (14:00–14:45 local, within 13:30–15:00)

## Verification

- Each saved local time was converted back to UTC and equals start_utc/end_utc. PASS.
- Each local interval lies within the participant's source availability. PASS.
- duration_minutes equals (end_utc − start_utc) in minutes. PASS.
- The event start equals the common-window start (14:00 UTC) and end equals start+45. PASS.
- No real event was created; only the sandbox outputs/event.json was written.
