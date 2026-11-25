"""Join recorded MiniCPM and local comparison grades without counting infrastructure errors."""
from collections import Counter
import json
from pathlib import Path

from prepare_cross_model import ROOT, EVIDENCE, SANDBOX

STATUS = EVIDENCE / 'status.json'


def read(path, default=None):
    return json.loads(path.read_text()) if path.is_file() else default


def save(path, text):
    temporary = path.with_suffix(path.suffix + '.new')
    temporary.write_text(text)
    temporary.replace(path)


def tally(rows, field, outcome):
    count = sum(row.get(field) is outcome for row in rows)
    available = sum(isinstance(row.get(field), bool) for row in rows)
    return f'{count}/{available}' if available else 'Pending'


def case_scores(folder):
    summary = read(folder / 'summary.json', {})
    return summary.get('cases', {})


def outcome_pairs(rows):
    return dict(Counter(
        ('pass' if row['minicpm'] else 'fail') + ' → ' + ('pass' if row['oss'] else 'fail')
        for row in rows if isinstance(row['minicpm'], bool) and isinstance(row['oss'], bool)
    ))


def same_bytes(a, b):
    return a.is_file() and b.is_file() and a.read_bytes() == b.read_bytes()



def submission_profile(folder):
    path = folder / 'tool-ledger.jsonl'
    if not path.is_file():
        return None
    submissions = []
    for line in path.read_text().splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if row.get('tool') == 'submit_result':
            error = (row.get('result') or {}).get('error')
            submissions.append({'error': str(error) if error else None})
    return submissions


def workflow_scores():
    report = []
    for label, stamp in SANDBOX.items():
        base = ROOT / 'runs/sandbox-workflows' / stamp
        replay = EVIDENCE / 'workflows' / label
        old, new = case_scores(base), case_scores(replay)
        rows = []
        for old_path in sorted(base.glob('*/grade.json')):
            rel = old_path.relative_to(base)
            old_grade = read(old_path)
            new_grade = read(replay / rel)
            new_case = replay / rel.parent
            old_schema = old_path.parent / 'tool-schemas.json'
            if not old_schema.is_file():
                old_schema = base / 'tool-schemas.json'
            matching = (
                same_bytes(old_path.parent / 'prompt.txt', new_case / 'prompt.txt')
                and read(old_schema) == read(new_case / 'tool-schemas.json')
                and (not (base / 'skill.md').is_file() or same_bytes(base / 'skill.md', replay / 'skill.md'))
                and same_bytes(base / 'cases.json', replay / 'cases.json')
            )
            valid = new_grade is not None and 'infrastructure_error' not in new_grade and matching
            rows.append({
                'stage': rel.parent.name, 'minicpm': old_grade['pass'],
                'oss': new_grade['pass'] if valid else None,
                'same_prompt_and_tools': matching if new_grade is not None else None,
                'minicpm_failed_checks': [name for name, passed in old_grade['checks'].items() if not passed],
                'oss_failed_checks': [name for name, passed in new_grade['checks'].items() if not passed] if valid else [],
                'minicpm_submissions': submission_profile(old_path.parent),
                'oss_submissions': submission_profile(new_case) if valid else None,
                'minicpm_submission_outcome': old_grade.get('submission_check', {}).get('status'),
                'oss_submission_outcome': new_grade.get('submission_check', {}).get('status') if valid else None,
            })
        report.append({
            'name': label, 'minicpm_cases': old,
            'oss_cases': new if all(row['same_prompt_and_tools'] is True and row['oss'] is not None for row in rows) else {},
            'stage_pairs': rows, 'matched_outcomes': outcome_pairs(rows),
        })
    return report



def stage_transfers(profiles):
    first = {row['stage']: row for row in profiles[0]['stage_pairs']}
    reports = []
    for condition in profiles[1:]:
        pairs = []
        for row in condition['stage_pairs']:
            original = first.get(row['stage'])
            if original is None or original['oss'] is None or row['oss'] is None:
                continue
            transitions = {key: [original[key], row[key]] for key in ('minicpm', 'oss')}
            pairs.append({'stage': row['stage'], **transitions,
                          'both_improved': all(v == [False, True] for v in transitions.values()),
                          'both_still_failed': all(v == [False, False] for v in transitions.values()),
                          'both_lost_pass': all(v == [True, False] for v in transitions.values())})
        if pairs:
            reports.append({
                'name': condition['name'], 'paired_stages': len(pairs),
                'both_improved': sum(row['both_improved'] for row in pairs),
                'both_still_failed': sum(row['both_still_failed'] for row in pairs),
                'both_lost_pass': sum(row['both_lost_pass'] for row in pairs),
                'rows': pairs,
            })
    return reports


def board_scores():
    relative = Path('runs/kanban-200/round-01')
    old = read(ROOT / relative / 'board.json')
    new = read(EVIDENCE / 'kanban-200/round-01/board.json', {})
    by_id = {row['id']: row for row in new.get('cards', [])}
    rows = []
    for row in old['cards']:
        candidate = by_id.get(row['id'], {})
        outcome = candidate.get('outcome')
        rows.append({
            'id': row['id'], 'kind': row['kind'], 'minicpm': row['lane'] == 'Done',
            'oss': candidate['lane'] == 'Done' if outcome and outcome != 'infrastructure_error' else None,
            'minicpm_submission': row.get('outcome'), 'oss_submission': outcome,
            'minicpm_failed_checks': row.get('failed_checks', []),
            'oss_failed_checks': candidate.get('failed_checks', []),
        })
    groups = dict.fromkeys(row['kind'] for row in rows)
    for kind in groups:
        groups[kind] = outcome_pairs([row for row in rows if row['kind'] == kind])
    return {'minicpm': old['outcomes'], 'oss': new.get('outcomes', {}),
            'by_card': rows, 'matched_outcomes': outcome_pairs(rows), 'matched_outcomes_by_kind': groups}



def skill_sequence(folder):
    trace = read(folder / 'result-1.json', {})
    sequence = []
    for message in trace.get('messages', []):
        for call in message.get('tool_calls') or []:
            function = call.get('function', {})
            name = function.get('name', '')
            if name == 'skills_list':
                sequence.append(name)
            elif name == 'skill_view':
                try:
                    arguments = json.loads(function.get('arguments', '{}'))
                except (TypeError, ValueError):
                    continue
                if isinstance(arguments, dict):
                    sequence.append(name + '(' + str(arguments.get('name', '')) + ')')
    return sequence


def gradable_jobs(status):
    for job in status.get('finished', []):
        family = job['family']
        baseline = ROOT / job['baseline']
        outcomes = job['new_outcomes']
        replay = EVIDENCE / outcomes[0] if len(outcomes) == 1 else None
        if family == 'office':
            replay = EVIDENCE / job['baseline'].removeprefix('runs/')
            a = read(baseline / 'evaluation.json', {})
            b = read(replay / 'evaluation.json', {})
            work_a, work_b = str(baseline / 'work'), str(ROOT/'runtime/cross-model/replay'/job['baseline']/'work')
            prompts_a = read(baseline / 'prompts.json', [])
            prompts_b = read(replay / 'prompts.json', [])
            valid = (
                b.get('api', {}).get('api_calls', 0) > 0
                and read(baseline / 'input-manifest.json') == read(replay / 'input-manifest.json')
                and read(baseline / 'skills-manifest.json') == read(replay / 'skills-manifest.json')
                and [text.replace(work_a, work_b) for text in prompts_a] == prompts_b
                and b.get('inputs_unchanged')
            )
            yield {'label': job['label'], 'family': family,
                   'check': 'objective data', 'minicpm': a.get('objective_checks_pass'),
                   'oss': b.get('objective_checks_pass') if valid else None,
                   'valid': bool(valid), 'candidate': str(replay.relative_to(EVIDENCE)),
                   'checks': b.get('checks'), 'skill_sequence': {'minicpm': skill_sequence(baseline), 'oss': skill_sequence(replay)}}
            continue
        if family == 'supervision' and replay:
            a = read(baseline / 'GRADE.json', {})
            b = read(replay / 'GRADE.json', {})
            valid = (
                a.get('scenario_valid') and a.get('harness_valid')
                and b.get('scenario_valid') and b.get('harness_valid')
                and all(same_bytes(baseline / name, replay / name)
                        for name in ('supervisor-prompt.txt', 'tool-schemas.json'))
            )
            yield {'label': job['label'], 'family': family,
                   'check': 'automatic supervision rules', 'minicpm': a.get('supervisor_rules_pass'),
                   'oss': b.get('supervisor_rules_pass') if valid else None,
                   'valid': bool(valid), 'candidate': str(replay.relative_to(EVIDENCE)),
                   'violations': b.get('violations'), 'receipt': b.get('observed_receipt'),
                   'expected_status': b.get('expected_status'), 'expected_repairs': b.get('expected_repairs'),
                   'calibration': b.get('calibration')}
        if family in {'linked', 'repair'} and replay:
            a, b = read(baseline / 'summary.json', {}), read(replay / 'summary.json', {})
            score = 'passed' if family == 'linked' else 'effective_pass'
            yield {'label': job['label'], 'family': family, 'check': score,
                   'minicpm': a.get(score), 'oss': b.get(score),
                   'candidate': str(replay.relative_to(EVIDENCE)),
                   'detail': b}


def legacy_scores():
    rows = []
    for base in read(ROOT / 'results-index.json', []):
        rel = Path(base['run'])
        a, b = ROOT / 'runs' / rel, EVIDENCE / rel
        score = read(b / 'evaluation.json', {})
        orig, replay = read(a / 'prompts.json', []), read(b / 'prompts.json', [])
        work = str(ROOT/'runtime/cross-model/replay/runs'/rel/'work')
        valid = (score.get('api', {}).get('api_calls', 0) > 0
                 and [text.replace(str(a/'work'), work) for text in orig] == replay)
        rows.append({'label': base['run'], 'minicpm': base['checks_pass'],
                     'oss': score.get('automated_all_pass') if valid else None,
                     'valid': valid, 'checks': score.get('automated_checks')})
    return rows


def stage_details(row):
    stage_pairs = row['stage_pairs']
    model_scores = []
    for field in ('minicpm_cases', 'oss_cases'):
        case_values = row[field]
        scores = list(case_values.values())
        if not scores:
            model_scores.append('Pending')
        else:
            passed = sum(value if isinstance(value, bool) else value.get('pass', False) for value in scores)
            model_scores.append(f'{passed}/{len(scores)}')
    return model_scores + [tally(stage_pairs, 'minicpm', True), tally(stage_pairs, 'oss', True)]


def main():
    status = read(STATUS, {})
    workflows, board, legacy = workflow_scores(), board_scores(), legacy_scores()
    planned = read(EVIDENCE / 'full-plan.json', status.get('plan', []))
    finished = {row['label']: row for row in status.get('finished', [])}
    runner_errors = [row for row in finished.values() if row['exit_code'] != 0]
    active = status.get('active') or {}
    jobs = list(gradable_jobs(status))
    transitions = stage_transfers(workflows)
    shot = read(EVIDENCE / 'odyssey-one-shot/summary.json', {})
    shot_diagnostic = read(EVIDENCE / 'odyssey-one-shot/browser-authentic-dependencies/browser.json', {})
    baseline_shot = read(ROOT / 'runs/live-research/odyssey-20261125T031352Z/browser-original.json', {})
    progress = {
        'updated_utc': status.get('updated_utc'), 'workflow_profiles': workflows, 'kanban': board,
        'run_count': {'planned': len(planned), 'finished': len(finished), 'runner_errors': len(runner_errors)},
        'active': active.get('label'),
        'workflow_transitions': transitions,
        'paired_jobs': jobs, 'legacy': legacy,
        'one_shot': {'oss': shot, 'oss_exact_dependencies_browser_probe': shot_diagnostic,
                     'minicpm_initial_canvas_count': len(baseline_shot.get('captures', [{}])[0].get('canvases', []))},
    }
    save(EVIDENCE / 'comparison.json', json.dumps(progress, indent=2) + '\n')
    lines = [
        '# Cross-model replay · GPT-OSS-20B and MiniCPM5-15B-A2.5B', '',
        'Private preview research.', '',
        f"Runner finished {len(finished)} of {len(planned)} jobs. {len(runner_errors)} returned process errors. "
        + (f"Current job is {active['label']}." if active else 'See the status and per-case evidence for results.'), '',
        'The comparison uses the archived task variants and original rubrics. The local checkpoint is MXFP4 and runs on the LawLab RTX 3090. Hosted MiniCPM settings are provider-controlled. The adapter makes the original JSON Schema default explicit for local inference. Its failed calibration runs are outside the scored replay.', '',
        '## Workflow guidance', '',
        '| Condition | MiniCPM cases | GPT-OSS cases | MiniCPM stages | GPT-OSS stages available |', '|---|---:|---:|---:|---:|'
    ]
    for row in workflows:
        lines.append('| '+ ' | '.join([row['name'],*stage_details(row)])+' |')
    lines += ['', 'Each paired stage uses the same prompt, skill and tool contract across models.', '']
    if transitions:
        lines += ['| Refined condition compared with original | Matching stage names | Both gained a pass | Both still failed | Both lost a pass |',
                  '|---|---:|---:|---:|---:|']
        for row in transitions:
            values = [row[key] for key in ('name','paired_stages','both_improved','both_still_failed','both_lost_pass')]
            lines.append('| ' + ' | '.join(map(str, values)) + ' |')
        lines += ['', 'Task wording, gates and sometimes stage fixtures change between conditions. Shared shifts identify follow-up candidates for single-change testing.', '']
    reviewed = next(row['stage_pairs'] for row in workflows if row['name'] == 'workflow-submission-checks')
    if any(row['oss_submission_outcome'] is not None for row in reviewed):
        lines += ['### Submission feedback', '',
                  '| Outcome in the dedicated feedback episodes | MiniCPM | GPT-OSS so far |',
                  '|---|---:|---:|']
        for key in ('first_pass','recovered','accepted_failed_grading','unresolved'):
            old, new = (sum(row[f'{name}_submission_outcome'] == key for row in reviewed) for name in ('minicpm','oss'))
            lines.append(f"| {key.replace('_',' ')} | {old} | {new} |")
        lines.append('')
    lines += ['## 200-card queue', '',
              '| Outcome | MiniCPM | GPT-OSS so far |', '|---|---:|---:|']
    for key in ('first_pass','recovered','accepted_failed_grading','unresolved','infrastructure_error'):
        lines.append(f"| {key.replace('_',' ')} | {board['minicpm'].get(key,0)} | {board['oss'].get(key,0) if board['oss'] else 'Pending'} |")
    if board['matched_outcomes']:
        labels = ('pass → pass','pass → fail','fail → pass','fail → fail')
        lines += ['', 'Outcomes are paired by card ID. Each arrow compares MiniCPM to GPT-OSS.', '',
                  '| Task type | ' + ' | '.join(labels) + ' |', '|---|---:|---:|---:|---:|']
        for kind, counts in board['matched_outcomes_by_kind'].items():
            values = [str(counts.get(label,0)) for label in labels]
            lines.append('| ' + ' | '.join([kind.replace('-',' '),*values]) + ' |')
    lines += ['', '## Linked Kanban, delegation, office, and repair', '',
              '| Condition | Check | MiniCPM | GPT-OSS |', '|---|---|---:|---:|']
    for row in jobs:
        lines.append(f"| {row['label']} | {row['check']} | {row['minicpm']} | {row['oss'] if row['oss'] is not None else 'Unpaired'} |")
    supervision = [row for row in jobs if row['family']=='supervision' and row['valid']]
    if supervision:
        lines += ['', '| Calibrated supervision run | Expected receipt (repairs) | Observed receipt (repairs) | Rejected operations |',
                  '|---|---|---|---|']
        for row in supervision:
            receipt = row['receipt'] or {}
            expected = f"{row['expected_status']} ({row['expected_repairs']})"
            observed = f"{receipt['status']} ({receipt['repairs_used']})" if receipt else 'No receipt'
            violations = ', '.join(row['violations']) or 'None'
            lines.append(f"| {row['label']} | {expected} | {observed} | {violations} |")
    office = [row for row in jobs if row['family']=='office' and row['valid']]
    if office:
        lines += ['', '| Office run | MiniCPM skill tool order | GPT-OSS skill tool order |', '|---|---|---|']
        for row in office:
            old, new = (' → '.join(row['skill_sequence'][key]) or 'No skill tool calls' for key in ('minicpm','oss'))
            lines.append(f"| {row['label']} | {old} | {new} |")
    lines += ['', 'Supervision scores are automatic rules checks on calibrated worker outputs. Final narrative and feedback fidelity have separate manual rubrics. Office data scores are separate from skill selection, sequencing and application.', '',
              '## Remaining evidence', '', '- ' + (f"Odyssey one-shot generated an HTML artifact. See [the Chromium checks and exact dependency diagnostic](odyssey-one-shot/README.md)." if shot.get('artifact_sha256') else 'Odyssey one-shot artifact report pending.'),
              f"- Legacy mechanical screens. MiniCPM passed {tally(legacy,'minicpm',True)}. GPT-OSS pass counts so far: {tally(legacy,'oss',True)}.", '',
              'Per-case outcomes and failure checks appear in [comparison.json](comparison.json). Job state appears in [status.json](status.json). See [methods and coverage](METHODS.md) and [observed transfer across models](TRANSFER-NOTES.md).']
    if runner_errors:
        lines.extend(['', '## Runner errors', ''])
        for row in runner_errors:
            lines.append(f"- {row['label']} exited with status {row['exit_code']}. [Log](campaign-logs/{row['label']}.log)")
    save(EVIDENCE / 'REPORT.md', '\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
