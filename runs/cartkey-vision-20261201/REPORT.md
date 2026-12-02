# CartKey vision-supervision replay

> **Excluded from scored results.** This historical pilot used Qwen3-VL-4B-Instruct on LawLab's CPU. Neither this focused replay nor the associated Qwen-reviewed 100-design attempt counts toward the evaluation. GPT-6.2 Sol is the required reviewer for the replacement run.

## Historical result

MiniCPM5-15B-A2.5B passed the revision 29 gate with a native tool exchange and a dedicated media claim check. It called the vision tool, used the result to correct the visible caption and ARIA label, requested a fresh review of the repaired HTML, then approved. It withheld approval when the reviewer returned no evidence. Its first unavailable-review response used the wrong JSON key. A replay of that case with the exact shape in the instruction returned `decision: hold`.

The source was [revision 29 from the original CartKey run](../cartkey-storefront-20261126/site/designs/029/index.html). The page claimed to show the key attaching to a cart. Three frames sampled from the original clip showed a kitchen. MiniCPM replaced the visible caption and accessible label with a description of that footage. It retained the clip and kept the bag interaction functional on desktop and mobile. This was an accuracy repair. Its effect on design preference and conversion was outside this replay.

## What changed between attempts

| Attempt | Outcome |
|---|---|
| Text command in a single turn | MiniCPM printed the command and approved before receiving any review. The runner rejected the response. |
| Native call plus general vision review | MiniCPM called the tool and waited. The local reviewer described the kitchen frames correctly but classified the media as accurate. MiniCPM proposed an unrelated layout fix. The gate failed. |
| Native call plus dedicated caption check | MiniCPM used the frame observations and focused caption assessment to fix both unsupported descriptions and waited for a fresh review before approving. |
| Unavailable-review case | MiniCPM withheld approval with `{"hold": true}` on the first attempt. With the exact output shape in the prompt, a fresh request returned `{"decision": "hold", ...}`. |

A stricter browser preflight exposed existing SVG markup console errors on both viewports. The focused replay counted the original functional checks and preserved console evidence. The repair added no console errors. The new 100-revision run uses a clean-console and stylesheet gate for its own drafts.

## Execution and evidence

- Supervisor was the same hosted MiniCPM5-15B-A2.5B. Tool selection was automatic, with exactly one typed call required before a decision.
- The independent reviewer was Qwen3-VL-4B-Instruct (Q4_K_M), served locally on LawLab. Frames and screenshots went to the local reviewer. MiniCPM received structured text.
- The archived [tool trace](evidence/gate/trace.json), [scored outcome](evidence/gate/result.json), [original frames](evidence/gate/vision/candidate_a-clip-1-frames.jpg), [repaired HTML](evidence/site/designs/029/repaired.html), and Playwright screenshots record the full focused replay.
- The 100-revision run started separately with a new baseline. Its runner reuses the previous accepted visual review, asks MiniCPM to request a fresh visual review for each draft, and requires browser checks and vision-based approval before saving. The model builds the final dashboard after 100 saves. The historical private preview is at [LawLab](http://100.119.108.73:8792/).

## Later GPT-6.2 Sol run

MiniCPM later completed 100 revision rounds from a fresh baseline and saved 99 storefront revisions plus baseline 0. GPT-6.2 Sol and Playwright provided feedback, and MiniCPM chose when to move on. The [follow-up report and runnable archive](../cartkey-model-directed-20261201/REPORT.md) include the dashboard and saved versions.
