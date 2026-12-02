# MiniCPM5-15B-A2.5B evaluation

[Hosted evaluation paper](docs/EVALUATION-PAPER.md) · Methods, scored results, the CartKey archives, and the 64K–256K context study.

[Local recipe test plan](docs/LOCAL-RECIPE-PLAN.md) · Release verification and the LawLab comparison for llama.cpp and vLLM.

[CartKey storefront design test](runs/cartkey-storefront-20261126/REPORT.md) · 29 saved revisions, visual review findings and a runnable archive.

[CartKey model-directed run](runs/cartkey-model-directed-20261201/REPORT.md) · 100 rounds, 99 saved revisions plus baseline 0, and the dashboard archive.

## Latest completed adaptive campaign

[Twenty attempted cycles: full report](protocol/adaptive-20261124/REPORT.md) · [Findings](protocol/adaptive-20261124/CONCLUSIONS.md) · [Candidate requirement](protocol/adaptive-20261124/REQUIREMENT.md). Nineteen live model trials; one infrastructure-invalid launch. Final supervision candidate passed 5/5 operational cases; latest office data passed 4/4, but sequencing and citation compliance remain imperfect. All evidence stays private. The older suite below remains retired.


**CURRENT MODE: one diagnostic case at a time. Bulk scheduler retired; see protocol/SEQUENTIAL-PLAN.md.**

**PRIVATE / EMBARGOED. Do not make public until Patrick explicitly authorizes publication after the model release.**

Evaluation run on LawLab using the installed Hermes Agent core and ModelBest early-access API. Original protocol in `protocol/PROTOCOL-v0.1.md`; executable prompts and synthetic fixtures are additions documented separately.

- `metadata/`: runtime version, redacted configuration and skill hashes.
- `briefs/`, `fixtures/`: exact tasks and controlled inputs.
- `runs/`: exact prompts, raw API transcripts, model/tool history, outputs and screening checks.
- `RESULTS.md`, `results-index.json`: incremental results. Automated screening is distinct from editorial and source verification.
- `scripts/`: reproducible Hermes driver, request recorder, preparation and private-only evidence upload.

Credentials, unrelated memories, runtime databases, and private infrastructure material are excluded. No stronger-model fallback. No output-token cap added. The model is instructed to inspect and use applicable skills; traces establish whether it did. Installed SOUL is preserved; authoritative Reel persona parity has not been established.

Protocol plan: one transport smoke; four family pilots; then 24 cases × 3 target-model repetitions. No baseline scores are inferred. Source and editorial audits remain separate from mechanical checks. A5 restores recorded conversation plus disk checkpoint after restarting the agent, not a UI resume test.
