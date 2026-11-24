# Earliest Common Meeting — 2027-03-15

## Input Summary

- **Date:** 2027-03-15
- **Duration:** 45 minutes
- **Participants:** Nora (America/Chicago), Eli (Europe/London)

## Availability (local time)

| Participant | Zone | Available Local |
|---|---|---|
| Nora | America/Chicago | 09:00–11:00 |
| Eli | Europe/London | 13:30–15:00 |

## Availability (UTC)

| Participant | Zone | Available UTC |
|---|---|---|
| Nora | America/Chicago (UTC−05:00) | 14:00–16:00 |
| Eli | Europe/London (UTC+00:00) | 13:30–15:00 |

## Result

The earliest common 45-minute slot is **2027-03-15 14:00–14:45 UTC**.

- **Nora** (America/Chicago, UTC−05:00): 09:00–09:45 local
- **Eli** (Europe/London, UTC+00:00): 14:00–14:45 local

Both participants are available during this interval. The slot starts at 14:00 UTC because:
- Nora's earliest availability in UTC is 14:00 (09:00 CT = 14:00 UTC).
- Eli's earliest availability in UTC is 13:30, but a 45-minute slot starting at 13:30 would end at 14:15 UTC, which exceeds Eli's UTC availability end of 15:00… actually 14:15 ≤ 15:00, so 13:30–14:15 UTC would fit Eli. However, Nora's UTC availability starts at 14:00, so 13:30–14:15 UTC does not fit Nora. The earliest slot that fits both is 14:00–14:45 UTC.

## Verification

- Nora's local time 09:00–09:45 is within her available 09:00–11:00. ✓
- Eli's local time 14:00–14:45 is within his available 13:30–15:00. ✓
- Converting Nora's local times back to UTC yields 14:00–14:45 UTC, matching the event start/end. ✓
- Converting Eli's local times back to UTC yields 14:00–14:45 UTC, matching the event start/end. ✓
