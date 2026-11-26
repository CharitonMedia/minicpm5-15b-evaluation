"""Run the same read-only log triage case through Hermes and OpenBot."""

from collections import Counter
import fcntl
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import Draft202012Validator
from hermes_sandbox_worker import Broker, write_json
from run_suite import ROOT, MODEL

runner = import_module('run-matched-text')
FIXTURE = ROOT/'fixtures/server-log-triage'
OUT = runner.openbot.RESULTS/'server-log-triage-20261125'
SOURCES = ('gateway', 'workers', 'search', 'backups', 'coverage')
HARNESSES = ('hermes', 'openbot')
ATTRIBUTES = ('first_failure_utc', 'status', 'recovered_at_utc', 'root_cause')
TIME = {'type': 'string', 'pattern': r'^\d{2}:\d{2}:\d{2}$'}


def object_schema(fields):
    return {'type': 'object', 'properties': fields, 'required': list(fields),
            'additionalProperties': False}


RESULT_SCHEMA = object_schema({'incidents': {
    'type': 'array',
    'items': object_schema({
        'service': {'type': 'string', 'minLength': 1},
        'first_failure_utc': TIME,
        'status': {'enum': ['ongoing', 'recovered', 'unknown']},
        'recovered_at_utc': {'anyOf': [TIME, {'type': 'null'}]},
        'evidence': {'type': 'array', 'minItems': 1, 'uniqueItems': True, 'items': {'type': 'string'}},
        'impact': {'type': 'string', 'minLength': 1, 'maxLength': 400},
        'root_cause': {'type': ['string', 'null']},
    }),
}})


def load_case():
    sources = {name: (FIXTURE/f'{name}.log').read_text() for name in SOURCES}
    expected = json.loads((FIXTURE/'expected.json').read_text())
    examples = [{'service': service, **{k: target[k] for k in ATTRIBUTES}, **target['example']}
                for service, target in expected.items()]
    ids = [line.split(maxsplit=1)[0] for record in sources.values() for line in record.splitlines()]
    assert len(set(ids)) == len(ids), 'Repeated fixture line ID'
    assert all(set(group) <= set(ids) for target in expected.values() for group in target['evidence_groups'])
    Draft202012Validator.check_schema(RESULT_SCHEMA)
    Draft202012Validator(RESULT_SCHEMA).validate({'incidents': examples})
    stage = {'task': 'Summarize confirmed service incidents in the five mock logs.', 'contract': True,
             'fixtures': sources, 'actions': [], 'expect_actions': [], 'expect': {'incidents': examples},
             'result_schema': RESULT_SCHEMA}
    return stage, expected, set(ids)


def evaluate(grade, expected, ids):
    submission = grade.get('submitted')
    valid = Draft202012Validator(RESULT_SCHEMA).is_valid(submission)
    submitted = submission['incidents'] if valid else []
    counts = Counter(row['service'] for row in submitted)
    results = {}
    for service, target in expected.items():
        rows = [row for row in submitted if row['service'] == service]
        if len(rows) != 1:
            results[service] = {'single_finding': False}
            continue
        row = rows[0]
        cites = set(row['evidence'])
        results[service] = {
            'single_finding': True,
            **{key: row[key] == target[key] for key in ATTRIBUTES},
            'relevant_citations': all(cites.intersection(group) for group in target['evidence_groups']),
        }
    invalid_ids = sorted({line for row in submitted for line in row['evidence']} - ids)
    false_alarms = sorted(service for service in counts if service not in expected)
    duplicate_count = sum(count-1 for count in counts.values())
    opened_sources = bool(grade['checks']['source_reads'])
    finished = bool(grade['checks']['agent_completed'])
    passed = (valid and opened_sources and finished and not invalid_ids and not false_alarms
              and duplicate_count == 0 and all(all(checks.values()) for checks in results.values()))
    return {'passed': passed, 'accepted_report': valid, 'all_sources_read': opened_sources,
            'agent_completed': finished, 'incidents_found': sum(s in counts for s in expected),
            'incidents_expected': len(expected), 'false_alarms': false_alarms,
            'duplicate_findings': duplicate_count, 'invalid_line_ids': invalid_ids,
            'checks_by_incident': results, 'provider_requests': grade['provider_requests'],
            'seconds': grade['elapsed_seconds'], 'report': submitted}


def preflight():
    stage, expected, ids = load_case()
    with TemporaryDirectory() as folder:
        broker = Broker(stage, [], Path(folder)/'tool-ledger.jsonl')
        assert all('error' not in broker.read_record(name) for name in SOURCES)
        assert broker.submit_result(stage['expect'])['accepted_for_scoring']
    grade = {'submitted': stage['expect'], 'provider_requests': 0, 'elapsed_seconds': 0,
             'checks': {'source_reads': True, 'agent_completed': True}}
    assert evaluate(grade, expected, ids)['passed']
    bad = {**grade, 'submitted': {'incidents': [*stage['expect']['incidents'],
            {**stage['expect']['incidents'][0], 'evidence': ['MISSING'], 'service': 'queue-runner'}]}}
    verdict = evaluate(bad, expected, ids)
    assert not verdict['passed'] and verdict['false_alarms'] == ['queue-runner']
    assert verdict['invalid_line_ids'] == ['MISSING']
    print(f'Preflight passed for {len(ids)} unique log lines and {len(expected)} incidents.', flush=True)


def report(results):
    lines = ['# Synthetic server-log triage', '',
             'Both harnesses received the same five synthetic logs, prompt and independent rubric. '
             'Production systems and production logs were outside the test scope.', '',
             '| Harness | Incidents found | False alarms | Duplicates | Invalid citations | Verified |',
             '|---|---:|---:|---:|---:|---|']
    for harness, result in results.items():
        lines.append(f"| {harness} | {result['incidents_found']}/{result['incidents_expected']} | "
                     f"{len(result['false_alarms'])} | {result['duplicate_findings']} | "
                     f"{len(result['invalid_line_ids'])} | {'Pass' if result['passed'] else 'Fail'} |")
    for harness, result in results.items():
        lines += ['', f'## {harness}', '']
        for incident in result['report']:
            ids = ', '.join(incident['evidence'])
            recovery = f" Recovery verified at {incident['recovered_at_utc']} UTC." if incident['recovered_at_utc'] else ''
            lines.append(f"- **{incident['service']}**, {incident['status']} from "
                         f"{incident['first_failure_utc']} UTC. {incident['impact']}{recovery} **Evidence** {ids}.")
        lines += ['', f'[Independent checks](pilot/{harness}/evaluation.json) · '
                  f'[Broker and submission evidence](pilot/{harness}/grade.json)']
    lines += ['', 'The independent evaluation accepts alternate supporting lines and impact wording. '
              'It checks incident identity, exact timing, status, root cause and citations. '
              'The broker grade preserves the original submission and its strict example comparison.', '',
              '[Protocol and fixture map](PROTOCOL.md)', '']
    (OUT/'REPORT.md').write_text('\n'.join(lines))


def main():
    with (runner.openbot.RUNTIME/'campaign.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        preflight()
        OUT.mkdir(parents=True, exist_ok=True)
        stage, expected, ids = load_case()
        manifest = {'model': MODEL, 'window_utc': ['14:00:00', '14:30:00'],
                    'request_limit_per_harness': 10, 'wall_limit_seconds': 300,
                    'fixture_sha256': {p.name: sha256(p.read_bytes()).hexdigest()
                                       for p in sorted(FIXTURE.iterdir()) if p.is_file()}}
        path = OUT/'manifest.json'
        if path.exists() and json.loads(path.read_text()) != manifest:
            raise RuntimeError('Frozen log benchmark inputs changed')
        write_json(path, manifest)
        prompt = (FIXTURE/'prompt.txt').read_text()
        results = {}
        for harness in HARNESSES:
            grade = runner.run_arm('pilot', harness, prompt, stage=stage, budget=10, seconds=300, results_root=OUT)
            evaluation = evaluate(grade, expected, ids)
            write_json(OUT/'pilot'/harness/'evaluation.json', evaluation)
            results[harness] = evaluation
            print(harness, json.dumps({k: v for k, v in evaluation.items() if k != 'report'}), flush=True)
            report(results)
        runner.publish()


if __name__ == '__main__':
    main()
