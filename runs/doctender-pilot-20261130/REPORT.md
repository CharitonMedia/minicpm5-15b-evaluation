# MiniCPM5 Doc Tender labeling pilot

**Private pre-release research.** This pilot tested MiniCPM5-15B-A2.5B on the Python Doc Tender v2 labeler. All names, documents, matter identifiers and test records are fictional.

Eight short documents produced 8/8 schema-accepted answers, 40/40 correct core fields and 8/8 cases with every core field correct. Required parties were present on 8/8 cases. The median hosted request time was 12.0 seconds. Timings reflect provider request and response wall time.

## Method

The runner used Doc Tender's unchanged build_prompt, label_one, label_acceptable and compose_name functions from checkout 87e533fd2c59d3f10ee308716329be80e4436792. It prepared PDFs, DOCX, a text file and an image-only PDF locally. Poppler, python-docx and Tesseract supplied extracted text. The configuration used a 22-type subset of Doc Tender's controlled vocabulary and one hosted request per document with JSON object mode. The benchmark recorded raw request bodies and responses without authentication headers.

The pilot covered the labeling and proposed filename stage. It excluded the live watcher, matter matching, category assignment, OCR model routing and any client-store reads or writes. The field grader compared document type, date, status, provenance and discovery classification against an answer key set before inference. Required-party coverage is separate. Filenames and summaries are available for review. Filename output is a candidate before the watcher's collision and lock checks.

## Results

| Document | Schema accepted | Core fields correct | Required parties present | Field misses |
|---|---|---|---|---|
| [01-signed-will](results/01-signed-will/result.json) | Yes | 5/5 | Yes | None |
| [02-unsigned-trust](results/02-unsigned-trust/result.json) | Yes | 5/5 | Yes | None |
| [03-filed-order](results/03-filed-order/result.json) | Yes | 5/5 | Yes | None |
| [04-opposing-discovery](results/04-opposing-discovery/result.json) | Yes | 5/5 | Yes | None |
| [05-scan-statement](results/05-scan-statement/result.json) | Yes | 5/5 | Yes | None |
| [06-undated-note](results/06-undated-note/result.json) | Yes | 5/5 | Yes | None |
| [07-filed-motion](results/07-filed-motion/result.json) | Yes | 5/5 | Yes | None |
| [08-warranty-deed](results/08-warranty-deed/result.json) | Yes | 5/5 | Yes | None |

## Filing stamp at the input boundary

Two long versions of the same fictional order put the filing stamp on opposite sides of the labeler's 100,000-character cutoff. The source documents share the same answer. The recorded request shows whether the stamp was delivered.

| Document | Source characters | Filing stamp reached the provider | Returned date | Returned status |
|---|---:|---|---|---|
| [09-order-stamp-in-window](results/09-order-stamp-in-window/result.json) | 92,198 | Yes | 2026-11-06 | filed |
| [10-order-stamp-past-cap](results/10-order-stamp-past-cap/result.json) | 108,151 | No | None | final |

The missing stamp in the second request is a Doc Tender input-boundary issue. Any date or status assertion on that case must be read against the text that actually reached the model. Both cases were held outside the eight-document baseline.

[Answer key](fixtures/answer-key.json) · [Structured results](summary.json) · [Source provenance and hashes](method.json) · [Runner](run_labels.py)

The second response passed schema validation with a null date and `final` status. The model gave no filing date once the stamp was unavailable, but the schema accepted its status guess. This matters for a worker that proposes labels before renaming. The input boundary should be recorded and incomplete documents routed to review or checked against the omitted pages before relying on filing status.

All ten recorded responses returned HTTP 200. ModelBest reported reasoning tokens as `usage.reasoning_tokens` in this non-streaming run. The pilot did not test streaming tool-call parsing.

## Reproduce the labeling pilot

Use the matching Doc Tender v2 source revision from [method.json](method.json). The [runner](run_labels.py) obtains its preview credential from the existing evaluation configuration. To rerun, copy this folder without `results/` and run `PYTHONPATH=/path/to/evaluation/scripts python3 run_labels.py --source /path/to/doc-tender-v2` from the copy. The original documents, extracted text and fixed labels are included under `fixtures/`. Reproducible fixture builders are included for the original eight documents and the two length cases.
