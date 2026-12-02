# CartKey storefront design test

MiniCPM5-15B-A2.5B produced 29 browser-verified revisions from a working storefront baseline. It built and revised responsive HTML, used the project media tools, and implemented working shopping interactions. Its visual and editorial judgment was unreliable when the review loop supplied page text and layout measurements.

| Item | Observed result |
|---|---|
| Assignment | Start with a simple storefront and ship 100 successive, materially different revisions |
| Delivered | Baseline plus 29 revisions. Patrick stopped the run during revision 30 |
| Model | MiniCPM5-15B-A2.5B through ModelBest |
| Tools | Playwright at desktop and mobile widths, plus Stillroom and free Pexels photos for individual creative assets |
| Review | Automated checks for page structure, image loading, responsive layout, buy-button behavior and screenshot difference |

## What the revision history shows

Designs 1, 12, 22 and 28 center on bag confirmation, previews or a modal. Layout changes are visible across those builds, while the shopping idea repeats. The lab scored rendered differences and functioning interactions. Customer conversion and independent aesthetic preference were outside the scoring rubric.

![Saved thumbnails of designs 1, 12, 22, 25, 28 and 29](evidence/contact-sheet.jpg)

[Design 29](site/designs/029/index.html) provides the strongest content check. Its caption and accessibility label describe a demonstration of the CartKey attaching to a shopping cart. The [referenced MP4](site/assets/stillroom/5676f13214f395fcb33fe55d/0.mp4) is a generated kitchen backdrop. The [media receipt](evidence/pexels-video-check.json) identifies the free Pexels source and the request for a background clip. The storefront passed the browser checks because the page, media and interaction functioned. Caption accuracy was outside those checks.

## What the model could inspect

The runner captured screenshots for the dashboard and compared the desktop pixels with earlier designs. MiniCPM received structured Playwright observations, including page text, element bounds, colors, responsive width and the interaction result. It could request a more detailed text report. The screenshots stayed with the runner, and the model received text observations only. The effect of a vision reviewer remains unmeasured.

The run supports assigning MiniCPM storefront implementation when the design direction has already been decided. For this workflow, visual design and approval need independent visual judgment, and media descriptions need a check against the assets they describe.

## Runtime observations

During the late run, the median interval attributable to an ordinary API response was about 76 seconds over 20 calls. The median local processing interval from response to saved design or retry was about 1.34 seconds. ModelBest reported two large reasoning outliers, at 517,017 and 410,309 tokens. The latter yielded no usable storefront. A further response was still streaming during revision 30. Patrick stopped the run at 29 saved revisions. These event-log timings describe this run on the preview endpoint.

[Assignment](harness/assignment.txt) · [Replay and verification instructions](REPRODUCE.md) · [Campaign event log](evidence/campaign.jsonl)

## Follow-up with model-directed revisions

MiniCPM later completed 100 revision rounds from a fresh baseline and saved 99 storefront revisions plus baseline 0. GPT-6.2 Sol and Playwright provided feedback, and MiniCPM chose when to move on. The [follow-up report and runnable archive](../cartkey-model-directed-20261201/REPORT.md) include the dashboard and saved versions.
