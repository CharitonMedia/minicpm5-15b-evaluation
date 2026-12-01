# CartKey vision-assisted 100-version run

The December 1, 2026 run ended at **0 of 100 saved revisions**. MiniCPM5-15B-A2.5B produced an accepted baseline, then used all three corrections on design 1 without passing the acceptance gates. The service stopped at 8:15 a.m. Central. The benchmark has a terminal result and was left stopped.

| Design 1 attempt | What blocked acceptance |
| --- | --- |
| 1 | The desktop frame differed from the baseline by 0.024. The preceding design threshold was 0.044. |
| 2 | The local vision reviewer saw no purchase path in the desktop first viewport and could not confirm the proposed live bag counter. MiniCPM requested repair. Playwright clicked the desktop button successfully, but its top edge was at y=1005 in an 860 px viewport. |
| 3 | The response failed the required `SUMMARY`, `FOCUS`, and complete HTML format check before browser verification. |
| 4 | The desktop frame differed from the baseline by 0.027. That still fell below 0.044. |

All five candidate-generation requests returned. The baseline and attempt 2 both produced a native vision call and a final decision using the local `cartkey-qwen3-vl-4b` reviewer. The repeated frame-difference failure and exhausted correction budget account for the service exit.

Playwright confirmed the baseline’s image, Troop 660 note and demo add-to-bag interaction at desktop and mobile sizes. The baseline HTML hash matched both its acceptance record and vision receipt. A fresh Playwright check rendered the paused dashboard at both sizes with zero page errors. The live dashboard, manifest, baseline and thumbnail returned HTTP 200 and matched their saved files. The rejected draft route returned 404. The final 100-item dashboard gate was never reached.

- [Run summary](full-run/result.json), [assignment fixture](full-run/runtime/assignment.txt), and [campaign log](full-run/runtime/campaign.jsonl)
- [Baseline acceptance and proof](full-run/runtime/designs/000) and [all four design 1 attempts](full-run/runtime/designs/001)
- [Saved preview and baseline page](full-run/site) and [follow-up browser and HTTP verification](full-run/verification)
- [Pilot report](REPORT.md) and [private LawLab dashboard](http://100.119.108.73:8792/)
