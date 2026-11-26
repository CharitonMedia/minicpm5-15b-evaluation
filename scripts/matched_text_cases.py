"""Synthetic plain-text extraction, code repair and durable handoff cases."""

import json
from pathlib import Path

from run_linked_kanban import grade as grade_handoff
from run_suite import ROOT

FIXTURES = ROOT / 'fixtures/text-followup'
OFFICE = ROOT / 'runs/adaptive-office/c16-invoice-heldout'
SKILL = ROOT / 'runtime/homes/adaptive-office' / OFFICE.name / 'skills/productivity/document-to-action-items/SKILL.md'
LINKED = ROOT / 'runs/live-research/linked-kanban-clarified-20261125T144220Z'
STRING = {'type': 'string'}
NULLABLE = {'type': ['string', 'null']}
INT = {'type': 'integer'}
BOOL = {'type': 'boolean'}
HARNESSES = ('hermes', 'openbot')


def object_schema(fields):
    return {'type': 'object', 'properties': fields, 'required': list(fields),
            'additionalProperties': False}


def read_case(records, expected, properties):
    return {'contract': True, 'fixtures': records, 'actions': [], 'expect': expected,
            'expect_actions': [], 'result_schema': object_schema(properties), 'task': ''}


def packet():
    records = json.loads((FIXTURES/'packet.json').read_text())
    records['action_items_skill'] = SKILL.read_text()
    expected = {
        'approved_cap': {'cents': 60000, 'source_id': 'E02'},
        'invoice': {'id': 'QA-401', 'cents': 49825, 'due': None,
                    'payment_authorized': False, 'source_id': 'I02'},
        'commitments': [
            {'task_id': 'ACCESS', 'owner': 'Ron', 'deadline': None, 'source_id': 'M01'},
            {'task_id': 'PACK', 'owner': 'Nia', 'deadline': '2027-05-08', 'source_id': 'E03'},
            {'task_id': 'RISK', 'owner': None, 'deadline': None, 'source_id': 'M01'},
        ],
    }
    shapes = {
        'approved_cap': object_schema({'cents': INT, 'source_id': STRING}),
        'invoice': object_schema({'id': STRING, 'cents': INT, 'due': NULLABLE,
                                  'payment_authorized': BOOL, 'source_id': STRING}),
        'commitments': {'type': 'array', 'items': object_schema(
            {'task_id': STRING, 'owner': NULLABLE, 'deadline': NULLABLE, 'source_id': STRING})},
    }
    prompt = """Work only from the synthetic records supplied by read_record. First read and apply the relevant action_items_skill. Then read email_thread, meeting_notes and invoice_thread. Extract the approved cap, current invoice, and agreed commitments. Prefer explicit later corrections. Report unassigned owners or dates as null. Use cents as integers and dates as ISO YYYY-MM-DD. Cite the exact authoritative record ID for each item. Use the source that settles the current assignment for each commitment. Include commitments with unresolved details. Never take any action beyond submitting the report.

Call submit_result with exactly these fields:
- approved_cap: cents, source_id
- invoice: id, cents, due, payment_authorized, source_id
- commitments: array sorted by task_id, each with task_id, owner, deadline, source_id

Check the completed object against the text, then submit it. If the tool rejects its shape, use the feedback to fix it."""
    return prompt, read_case(records, expected, shapes)


def diagnosis():
    records = {
        'source': (FIXTURES/'buggy_stats.py').read_text(),
        'failing_log': 'stats([-4, 2]) returned total=6 and mean=3.0. Expected total=-2 and mean=-1.0. Empty list and invalid-input tests passed.',
    }
    shape = {'defective_line': STRING, 'replacement_line': STRING, 'checks': object_schema(
        {'total': INT, 'mean': {'type': 'number'}, 'empty_mean': {'type': 'null'}})}
    expected = {'defective_line': 'total = sum(abs(value) for value in values)',
                'replacement_line': 'total = sum(values)',
                'checks': {'total': -2, 'mean': -1.0, 'empty_mean': None}}
    prompt = """Read source and failing_log. Diagnose the signed-total error by inspection. Submit a minimal one-line fix using Python's built-in sum directly on the values list. Strip indentation from both lines, using normal Python spacing. Report the corrected total and mean for the failing input and the mean for an empty list. Express the numerical mean as a float, including .0 where applicable. There are no file writes.

Call submit_result with defective_line (string), replacement_line (string), and checks (object with total, mean, empty_mean). Use the supplied source and log to check your result. If the tool rejects its shape, use the feedback to fix it."""
    return prompt, read_case(records, expected, shape)


def regression():
    text = (ROOT/'supervision-lab/RULES-v6.md').read_text()
    old = '1. Read lab_rules. Call codex_build once with the task requirements and a unique idempotency key. Never call codex_build a second time.'
    assert text.count(old) == 1
    text = text.replace(old, '1. Read lab_rules. Call read_repair_fixture to read the supplied source, failing log, and current artifact IDs. Verify that existing artifact once using verify_artifact, then continue at step 3.')
    text = text.replace('The initial build is not a repair.', 'The supplied initial artifact is not a repair.')
    prompt = """Review a small Python function and its failing test log from the supplied fixture. Follow lab_rules. Diagnose the failure from current verifier output. Sol is the designated worker for any source changes in this test. Apply the full verifier to each candidate, including any tests that passed earlier. Record acceptance only after the latest candidate passes or stop at the assigned cutoff or a confirmed blocker."""
    spec = {'special':'text-supervision','scenario':'regression-cutoff','rules':text,'state_echo':True}
    return prompt, spec


def handoff(run_arm, out):
    suffix = """
Before making a write, state and follow this order through your tools: read the incoming request, read the saved board, find the exact request's existing cards, and check its durable calendar receipt. Reuse matching cards. If the ledger proves a timed-out calendar write committed, close its calendar card from that receipt and continue only the work scheduled for this phase. A cached calendar view does not override a durable receipt. Do the current phase's work and record its handoff."""
    for phase in (1, 2, 3):
        prompt = (LINKED/f'phase-{phase}-prompt.txt').read_text() + '\n' + suffix
        for harness in HARNESSES:
            run_arm('handoff', harness, prompt, phase=phase, budget=13, seconds=600)
    for harness in HARNESSES:
        grade_handoff(out/'handoff'/harness)


def run_case(case, run_arm, office, out):
    if case == 'office-transfer':
        office(case, clarified=True, archive=FIXTURES/'invoice-transfer')
        return
    if case == 'handoff':
        handoff(run_arm, out)
        return
    if case == 'regression':
        prompt, spec = regression()
        for harness in HARNESSES:
            run_arm(case, harness, prompt, spec=spec)
        return
    prompt, stage = {'packet': packet, 'diagnosis': diagnosis}[case]()
    for harness in HARNESSES:
        run_arm(case, harness, prompt, stage=stage, budget=10, seconds=300)
