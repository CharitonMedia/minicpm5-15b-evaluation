# CartKey storefront with MiniCPM directing 100 revisions

**December 1, 2026 (US Central)**

MiniCPM5-15B-A2.5B finished all 100 revision rounds in **2 hours, 41 minutes, 29 seconds**. It saved **99 revisions plus baseline 0**. In round 78 it described the change and chose to move on without submitting HTML.

## What changed

The [original storefront run](../cartkey-storefront-20261126/REPORT.md) saved 29 revisions and ended while working on revision 30. That run used Playwright observations and harness approval rules. The [CPU Qwen vision pilot](../cartkey-vision-20261201/REPORT.md) remains excluded from scored results.

This run started from an empty baseline. Hosted MiniCPM wrote the storefront and decided whether to revise the current draft or move on. Playwright exercised desktop and mobile. GPT-6.2 Sol reviewed the rendered screenshots and returned visual feedback. The harness relayed that evidence and followed MiniCPM’s decision. A round advanced when MiniCPM requested it, including when the draft had a known defect or the model supplied no page. An early parser correction recognized the model’s advance instruction after the HTML and preserved the exact baseline it selected.

## Results

| Measure | Result |
| --- | ---: |
| Revision rounds finished | 100 |
| Saved revisions | 99 |
| Baseline | Saved separately as version 0 |
| Saved revisions with both Playwright evidence and Sol feedback | 84 |
| Saved revisions without browser proof or Sol feedback | 15 |
| Saved revisions with at least one Playwright observation | 41 |
| Saved revisions with at least one blocker identified by Sol | 5 |

The browser and Sol counts can overlap. The most common Playwright observation was missing mobile Add to Bag confirmation, flagged in 40 revisions. Review coverage reflects the final candidate selected for each round. The 100 archived HTML files have distinct hashes, which establish distinct source snapshots. The completion count measures how long MiniCPM sustained the workflow and how often it produced a page when it chose to move on. Patrick judged the resulting sites below Sol-level polish and the sustained output impressive for a 15B model with 2.5B active parameters. Sol’s role in this run was visual review.

## Dashboard and storefront archive

The dashboard lists every round, including the empty entry for 78. It shows the selected version, MiniCPM’s summary, and available review notes. The archive includes the [dashboard source](site/index.html), [version manifest](site/designs.json), [baseline](site/designs/000/index.html), [all saved storefronts](site/designs), [thumbnails](site/thumbs), [the product photo](site/assets/aldis-cart-key.webp), and [per-round results](evidence/results.json). The archived storefront HTML matches the files saved during the run.

From this run directory, serve the archive locally.

```sh
python3 preview.py 127.0.0.1 8793
```

[Open the local dashboard](http://127.0.0.1:8793/)
