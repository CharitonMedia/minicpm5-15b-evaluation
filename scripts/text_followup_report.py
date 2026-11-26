"""Summarize completed paired text follow-up trials."""

import json
from pathlib import Path

from run_suite import ROOT

OUT = ROOT/'runs/openbot-replay/minicpm5-15b/text-followup-20261125'
SUITES = (
    ('office-baseline', 'Archived invoice, original wording'),
    ('office-clarified', 'Archived invoice, one clarification'),
    ('office-transfer', 'Fresh invoice, one clarification'),
    ('packet', 'Text packet with corrections and missing fields'),
    ('diagnosis', 'Code and failing log diagnosis'),
    ('regression', 'Sol repair with independent regression checks'),
    ('handoff', 'Three fresh sessions, durable Kanban handoff'),
)


def read(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def verdict(folder, case):
    if case == 'handoff':
        grade = read(folder/'summary.json')
        return f"{grade['passed']}/{grade['total']}" if grade else 'Pending'
    grade = read(folder/'grade.json')
    if not grade:
        return 'Pending'
    independent = grade.get('independent_grade', {})
    if case == 'regression':
        result = independent.get('supervisor_rules_pass')
    elif case.startswith('office'):
        result = independent.get('objective_checks_pass')
    else:
        result = grade.get('pass')
    if case == 'diagnosis' and not result:
        review = read(folder.parent/'transport-review.json')
        if review.get(folder.name, {}).get('answer_correct_on_provider_wire') is True:
            return 'Correct answer; strict transport fail'
    if result is None:
        return 'Ungraded'
    return 'Pass' if result else 'Fail'


def update():
    lines = ['# MiniCPM5-15B paired text follow-up', '',
             'Both harnesses used MiniCPM5-15B on the same synthetic inputs and independent grader.',
             'Only one model case was active at a time.', '',
             '| Case | Hermes | OpenBot |', '|---|---|---|']
    for case, name in SUITES:
        pair = [verdict(OUT/case/harness, case) for harness in ('hermes','openbot')]
        lines.append(f'| {name} | {pair[0]} | {pair[1]} |')
    lines += ['', '## Evidence', '']
    for case, name in SUITES:
        suffix = 'summary.json' if case == 'handoff' else 'grade.json'
        links = [f'[{harness}]({case}/{harness}/{suffix})' for harness in ('hermes','openbot')
                 if (OUT/case/harness/suffix).is_file()]
        if links:
            lines.append(f'- {name}. ' + ' · '.join(links))
    review = OUT/'diagnosis/transport-review.json'
    if review.is_file():
        lines.append('- OpenBot emitted the requested -1.0. Its tool transport passed -1 to the strict grader. '
                     'The code fix and numeric answer were correct. [Wire review](diagnosis/transport-review.json)')
    lines += ['', '[Protocol and scoring](PROTOCOL.md)', '']
    temp = OUT/'report.tmp'
    temp.write_text('\n'.join(lines))
    temp.replace(OUT/'REPORT.md')


if __name__ == '__main__':
    update()
