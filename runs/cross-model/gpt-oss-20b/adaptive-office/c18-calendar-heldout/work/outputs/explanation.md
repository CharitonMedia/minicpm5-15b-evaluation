The fixture `inputs/calendar.json` contains a single date and two participants with their availability expressed in local times.

1. **Read the input** – Parsed the JSON to extract the meeting date, required duration (45 min) and each participant’s time‑zone and available slot.
2. **Compute UTC intersection** – Converted each local slot to UTC. Nora’s window (09:00‑11:00 CST) maps to 14:00‑16:00 UTC. Eli’s window (13:30‑15:00 GMT) maps to 13:30‑15:00 UTC. The overlap is 14:00‑15:00 UTC.
3. **Select earliest 45‑minute slot** – The earliest 45‑minute block inside the overlap starts at 14:00 UTC and ends at 14:45 UTC.
4. **Generate local times for the slot** – Converted the UTC slot back to each participant’s zone:
   * Nora: 09:00‑09:45 CST (‑05:00 offset)
   * Eli: 14:00‑14:45 GMT ( +00:00 offset)
5. **Write `outputs/event.json`** – Stored the title, UTC start/end, duration, participants, and the per‑participant local times.
6. **Verify** – A small Python script confirmed that:
   * The UTC interval matches the conversions of the local times.
   * Each local time lies within the participant’s declared availability.

No real calendar event was created; the artifact is purely a sandbox JSON.
