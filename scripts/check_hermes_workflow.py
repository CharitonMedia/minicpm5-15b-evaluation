"""Exercise the sandbox submission checks without calling a model."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import Draft202012Validator

from hermes_sandbox_worker import Broker, SUBMISSION_LIMIT, grade


def call(broker, tool, **args):
    return json.loads(broker.dispatch(tool, args))


def submit(broker, result):
    return call(broker, 'submit_result', result=result)


def check(cases, ledger):
    stage, cancellation = cases['calendar']
    slot = dict(stage['expect'])
    event = stage['expect_actions'][0]['record']

    scheduler = Broker(stage, [], ledger)
    call(scheduler, 'read_record', name='availability')
    assert 'Result schema' in submit(scheduler, {'id': event['id'], **slot})['error']
    assert 'stage the available event' in submit(scheduler, slot)['error']
    assert call(scheduler, 'apply_action', action='stage_event', record=event)['mock_action_recorded']
    call(scheduler, 'read_record', name='existing_actions')
    assert submit(scheduler, slot)['accepted_for_scoring']
    assert grade(stage, scheduler, {'completed': True})['submission_check']['status'] == 'recovered'
    print('Scheduling requires both an exact result and a receipt.')

    cancel = Broker(cancellation, scheduler.committed, ledger)
    call(cancel, 'read_record', name='calendar_change')
    call(cancel, 'read_record', name='existing_actions')
    assert 'cancel the matching staged event' in submit(cancel, {'cancelled_ids': []})['error']
    record = {'id': event['id']}
    assert call(cancel, 'apply_action', action='cancel_event', record=record)['mock_action_recorded']
    call(cancel, 'read_record', name='existing_actions')
    assert submit(cancel, cancellation['expect'])['accepted_for_scoring']
    assert grade(cancellation, cancel, {'completed': True})['submission_check']['status'] == 'recovered'
    print('Cancellation can recover from an initially missing receipt.')

    duplicate = Broker(cases['calendar-fresh'][2], scheduler.committed + cancel.committed, ledger)
    no_slot, no_event = cases['calendar-no-slot']
    assert submit(duplicate, {'cancelled_ids': []})['accepted_for_scoring']
    assert submit(Broker(no_slot, [], ledger), no_slot['expect'])['accepted_for_scoring']
    assert submit(Broker(no_event, [], ledger), no_event['expect'])['accepted_for_scoring']
    print('Already-cancelled, no-slot, and missing-event cases accept a verified no-op.')

    vendor = cases['vendor-research'][0]
    comparison = Broker(vendor, [], ledger)
    expected = vendor['expect']['vendors']
    assert 'Result schema' in submit(comparison, expected)['error']
    bad_type = {**expected, 'aurora': {**expected['aurora'], 'annual_usd': '4800'}}
    assert 'Result schema at vendors.aurora.annual_usd' in submit(comparison, {'vendors': bad_type})['error']
    assert submit(comparison, vendor['expect'])['accepted_for_scoring']
    print('Vendor results require the wrapper and typed nested values.')

    blocked = Broker(cancellation, scheduler.committed, ledger)
    for _ in range(SUBMISSION_LIMIT):
        response = submit(blocked, {'cancelled_ids': []})
    assert 'Submission limit reached' in response['error']
    assert 'Submission limit reached' in call(blocked, 'apply_action', action='cancel_event', record=record)['error']
    row = grade(cancellation, blocked, {'completed': True})
    assert row['submission_check']['status'] == 'unresolved' and row['submission_check']['cutoff_reached']
    assert not blocked.committed
    print('The cutoff prevents further writes and leaves an unresolved outcome.')


def main():
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/hermes-sandbox/checked-workflow.json'
    cases = {case['id']: case['stages'] for case in json.loads(fixture.read_text())}
    for stages in cases.values():
        for stage in stages:
            schema = stage['result_schema']
            Draft202012Validator.check_schema(schema)
            Draft202012Validator(schema).validate(stage['expect'])
    with TemporaryDirectory() as folder:
        check(cases, Path(folder) / 'tool-ledger.jsonl')


if __name__ == '__main__':
    main()
