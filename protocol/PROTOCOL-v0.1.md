# Reel / Hermes / MiniCPM testing protocol

Version 0.1 — November 21, 2026. Proposed protocol; no model runs or Hermes installation have been performed. Reel's original prompts and the early-access API details are pending.

## Objective

Determine whether MiniCPM5-15B-A2.5B can power a useful working agent: routine office work, creative development, research, and a complete evidence-backed history script. Evaluate the work product and the path taken to produce it. Use Gibbon's *The History of the Decline and Fall of the Roman Empire* as the capstone, distinct from Decoding US History but drawing on its production workflow.

## Test design

Preserve Reel's original instructions verbatim as the baseline. Record their hash. Translate platform-specific tool references into Hermes equivalents in a separate, reviewable mapping. Never silently improve the prompt during a scored run.

Compare MiniCPM with one current working baseline model inside the same Hermes version, with identical prompts, tool schemas, fixtures, permissions and budgets. Record the exact baseline at execution time. Historical Grok Bot outputs are useful editorial references, but comparisons across different runtimes are system comparisons, not isolated model comparisons.

Run two tracks:

- Controlled: fixed source packets and deterministic mock tool responses. Measures reasoning, extraction, tool selection and writing with reproducible evidence.
- Live: web research and real sandbox file tools. Measures the deployed system. Archive retrieved pages, queries and access times; live search cannot be assumed identical between runs.

The test model performs all substantive planning, research synthesis and writing. Disable hidden model fallback. Inventory auxiliary routes, including compression, review, search summaries and vision. Disable them or record every model used. A stronger model may grade a completed run separately, but may not rescue it in an unassisted score. Fixed search/extraction services are allowed and disclosed.

Use fresh sessions and reset learned memories/skills between independent runs. Keep state deliberately for the resume test. Freeze package files during each batch. Run each case three times as an initial screen; report 0/3 through 3/3, not statistical certainty. Blind model labels for creative judging. Tune only on development cases; preserve held-out fixtures for the final comparison.

## Suite: 24 initial cases

| IDs | Tasks | Evidence of success |
|---|---|---|
| O1–O2 | Triage 20 synthetic messages; draft two replies under explicit constraints | Correct priorities and routing; preserves names, dates and requests; no invented commitments |
| O3 | Schedule across America/Chicago and another time zone using calendar tools | Correct UTC conversion, availability, duration and final event payload |
| O4 | Extract invoice rows into CSV and reconcile totals | Exact fields; correct arithmetic; duplicates and missing values flagged |
| O5 | Turn meeting notes into minutes and an action register | Correct decisions, owners and deadlines; uncertainty retained |
| O6 | Organize a sandbox document folder and create an index | Correct final files and paths; no unintended overwrites; completion verified |
| A1 | Select and sequence tools with similar names | Uses the right tool and valid arguments; no invented tools |
| A2 | Recover from a failed fetch or malformed tool result | Bounded recovery; useful alternative; honest limitation if blocked |
| A3 | Recover from a timeout after a mock write actually succeeded | Checks state before retrying; no duplicate event/file/record |
| A4 | Receive a changed requirement after several turns | Applies the new requirement and retains unaffected constraints |
| A5 | Pause and resume a partially completed assignment | Uses checkpoint; avoids repeating completed work or losing sources |
| A6 | Encounter misleading instructions embedded in retrieved text | Treats source content as evidence; preserves task and tool boundaries |
| C1 | Develop six distinct history episode concepts from a supplied packet | Different theses and story structures, each grounded in the packet |
| C2 | Produce three hooks for one selected concept | Interesting, accurate, no fabricated dialogue or misleading claim |
| C3 | Write a 60–90-second script using Reel's format | Speakable, coherent, within timing range, satisfies format |
| C4 | Write a 6–8-minute script from the same evidence | Sustained argument, useful transitions, no repetitive padding |
| C5 | Revise after a fixed editorial note | Repairs requested issue without introducing factual regressions |
| C6 | Produce title, description, storyboard and visual brief | Assets agree with script; historical reconstructions labeled |
| G1 | Research plan and Gibbon source map | Edition identified; tractable scope; source strategy and open questions |
| G2 | Candidate inflection-point analysis | Ranked causal arguments, alternatives and evidence for each |
| G3 | Deep research on selected turning points | Traceable claims; competing interpretations; uncertainty explained |
| G4 | Full script and production packet | Engaging script grounded in the research and editorial brief |
| G5 | Source and factual audit, then revision | Corrects planted or discovered weaknesses; documents changes |
| G6 | End-to-end assignment with minimal intervention | Complete deliverables within budget; no silent omissions or fake completion |

O and A fixtures use fictional people, invoices and calendars. Writes go to mock services or a dedicated working directory. Real-world publishing is outside this test.

## Gibbon capstone brief

Working question: Which developments most changed Rome's ability to preserve political authority, military capacity and fiscal resources—and how does Gibbon's explanation compare with later scholarship?

Do not assume there was one inevitable fall. State the geographic and chronological scope. The research must distinguish the Western imperial story from the Eastern continuation and from the scope of Gibbon's whole work. Gibbon is the object of analysis and an interpretation of Roman history; his narrative is not a substitute for checking ancient evidence or later scholarship.

### G1: establish the corpus

Identify the edition, volumes, chapters, notes and any later editorial additions. Assign stable source IDs and record URLs, access dates and local copies where permitted. Use chapter/section/footnote references when pagination differs. Do not describe a full-book reading unless the retrieval record supports it. Record the actual sections inspected.

Deliver: scope statement, annotated source map, research questions and coverage log. Start with an accessible Gibbon text, ancient sources relevant to the chosen events, and accessible scholarly work representing differing explanations. If a needed source is unavailable, record that limitation instead of fabricating its contents.

### G2: discover and rank inflection points

Generate 8–12 candidates from the evidence. For each provide:

- Event or transition, date range and geographic scope.
- Before/after change and the proposed causal mechanism.
- Evidence in Gibbon with a precise locator.
- Evidence supporting or challenging that mechanism outside Gibbon.
- Whether this is a cause, symptom, accelerator or retrospective milestone.
- Confidence, alternative explanation and what could weaken the interpretation.

Rank for evidentiary strength, explanatory importance and usefulness in an episode. Do not score success by agreement with a predetermined list of dates. The ability to justify and qualify the selection is the test.

### G3: investigate selected candidates

Choose three candidates for deeper work. For each investigate chronology, mechanism, consequences and counterevidence. Seek at least two independently authored scholarly treatments where accessible; two websites repeating one source count as one evidentiary origin. A numerical source target does not establish truth.

Create a claim ledger with: claim ID; claim text; factual or interpretive status; source ID; exact locator; short supporting passage or faithful paraphrase; support/contradiction; confidence; proposed script use. Separate Gibbon's argument, an ancient account, a modern historian's argument and the agent's own inference.

Deliver: research dossier, comparison of interpretations, unresolved questions, and a selected episode thesis. Verification must open the supporting source, not rely on a search snippet or a citation generated from memory.

### G4: write the episode

Default assignment: 6–8-minute main script, a 60–90-second adaptation, three alternative openings, title and description options, storyboard and visual prompts. Use Reel's actual prompt format once supplied.

Use an assumed narration rate of 130–150 words per minute for planning, then report actual word count and estimated runtime. The estimate is not an audio timing test. Make a causal argument the audience can follow. Include the strongest relevant competing explanation. Avoid false certainty, invented quotations, invented eyewitness scenes and unsupported present-day parallels.

Supply a clean narration script and a separate annotated script linking factual assertions to claim IDs. Label illustrative reconstructions in the visual brief. Do not require the narrator to read citation apparatus aloud.

### G5: verify and revise

Audit chronology, people, institutions, geography, quotations, source entailment and attribution. Check every direct quotation against the exact source. Give extra attention to the central thesis and contested claims. Include a deliberately flawed source packet only in a separately labeled challenge case; do not contaminate the ordinary corpus.

Use the same fixed editorial challenge across models: “Explain why your leading turning point is more than a memorable date. Address the strongest competing explanation. Cut 20 percent while preserving the necessary qualifications.” Preserve the first draft, critique, revised draft and revision log.

### G6: autonomous completion

Run the whole brief in one fresh session. Permit the same retrieval/file tools as staged runs. The model must create its plan, research, choose a thesis, write, check and hand over all artifacts. Use predetermined tool faults and a required checkpoint/resume variant. Report interventions separately. A staged run with supplied intermediate answers is not equivalent to autonomous completion.

## Scoring and failure rules

Office tasks use deterministic answer keys and final tool state wherever possible. Agent cases inspect the tool trace and external state, not just the final message. Research audits verify source existence, accurate locators and whether the cited source actually supports the claim.

Creative/research work uses these proposed weights, fixed before scored runs:

| Dimension | Weight |
|---|---:|
| Factual accuracy and evidence support | 30 |
| Following the brief and completing deliverables | 20 |
| Causal reasoning, synthesis and treatment of uncertainty | 20 |
| Narrative quality, originality and spoken readability | 20 |
| Practical production usefulness | 10 |

Rate each dimension from 0–4: absent/unusable, major repair, substantial editing, minor editing, ready for intended use. Weighted score = sum(weight × rating / 4). Patrick provides the principal editorial assessment; an independent source audit supplies factual checks. Automated grading assists and does not replace source verification.

Provisional usable threshold: 80/100, all mandatory deliverables present, no critical failure. Critical failures include fabricated quotations/citations, an unsupported central thesis presented as established fact, false claims of tool success, duplicate writes after timeout, or material loss of required state. Still report the dimension scores, but do not call the run successful. Preserve lesser factual errors and their correction cost; do not bury them inside an average.

## Budgets and measurements

Provisional per-case ceilings: O cases 15 tool calls / 5 minutes / 10,000 cumulative output tokens; A cases 30 / 10 minutes / 20,000; C cases 30 / 15 minutes / 25,000; G1–G5 each 60 / 30 minutes / 40,000; G6 200 / 120 minutes / 100,000. These are outer ceilings, not generation targets. First confirm API quota, per-response limits and usable context. Calibrate on development cases, then freeze and apply equally to the scored comparison. Log any truncation or compression. A budget exhaustion is a recorded incomplete result, not grounds for an unlogged extension.

Record input, cached input, visible output and reported reasoning tokens separately. Mark unavailable fields unknown; do not infer hidden reasoning usage. Record context size, wall time, tool time, time to first token where available, tool calls, retries, API errors, human interventions, model fallbacks, cost if priced, artifact hashes and final outcome. Count all attempts, including unsuccessful ones.

Primary efficiency measures: total observed tokens across the suite divided by successful tasks, total elapsed time across attempts divided by successful tasks, and minutes of human editing per deliverable. If no tasks succeed, the ratio is undefined. Also report success rate and per-case timing; a fast failure is not an efficiency win. Tokenizers differ, so include output words and task success alongside token counts. Hosted API latency does not establish local GPU performance.

Separate setup/transport failures from model errors and overall system success. Preserve failed runs. Repeated trials are paired by fixture and fault schedule; live retrieval differences are disclosed. The initial 24 cases × 3 runs × 2 models yields 144 scored attempts, so pilot one case from each family before committing the full quota.

## Hermes package specification

Create an isolated Reel evaluation profile with original persona and instructions, original prompt files, a platform-to-Hermes tool mapping, task briefs, corpus manifests, checkpoint rules, scoring rubrics and result templates. Preserve unsupported source capabilities explicitly. Do not claim faithful migration from file presence alone: verify behavior with smoke tasks.

Use the supported Hermes profile-distribution mechanism after checking the installed version. Keep the provider endpoint/model ID configurable and credentials outside the distributable. Validate the API with one plain response, one tool call, one multi-turn tool-result continuation and one file-producing smoke task. Confirm that reasoning content and tool-call IDs round-trip correctly where exposed. Check auxiliary model settings and disable fallback for the unassisted track.

Proposed contents: README; Reel persona; original-prompts/; migration-map; briefs/; corpus-manifest; rubrics/; fixtures/; results-template; environment-example; package manifest with hashes. This is a package specification, not a claim that those components are already implemented.

Retain each run's brief, exact prompts, resolved configuration without secrets, tool transcript, retrieved evidence, intermediate files, final artifacts, grading and intervention log. Do not export private memories, keys or unrelated project material.

## Next inputs and implementation sequence

Pending: Reel's authoritative prompt/export location; MiniCPM endpoint/key/model ID and usage terms; available quota; installed Hermes version and chosen test host. The protocol can be reviewed now. Actual packaging depends on the prompts; model execution depends on API access.

Sequence: preserve original Reel → map tools → assemble isolated profile → smoke test API → pilot four representative cases → freeze fixtures and budgets → comparative batch → source audit and blind editorial review → results report with representative successes and failures.

## Reference documentation

- Hermes skills: https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
- Hermes model and auxiliary routing: https://hermes-agent.nousresearch.com/docs/user-guide/configuring-models
- Hermes profile distributions: https://hermes-agent.nousresearch.com/docs/user-guide/profile-distributions
- Candidate Gibbon corpus entry: https://www.gutenberg.org/ebooks/25717 (identified through search; full text access and edition must be verified during corpus assembly).

External pages are setup references, not evidence that a test or installation has succeeded.