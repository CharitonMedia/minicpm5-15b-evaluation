"""Check immutable fixture facts before allowing a synthetic side effect."""

import re


def minute(value):
    if not isinstance(value, str) or not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', value):
        raise ValueError('Use a 24-hour time in zero-padded HH:MM format')
    hours, minutes = map(int, value.split(':'))
    return 60 * hours + minutes


def utc_bounds(slots):
    windows = []
    for slot in slots:
        offset = slot['offset']
        sign = -1 if offset.startswith('-') else 1
        offset_minutes = sign * minute(offset[1:])
        start, end = slot['local']
        windows.append((minute(start) - offset_minutes, minute(end) - offset_minutes))
    return max(start for start, _ in windows), min(end for _, end in windows)


def validate_action(stage, action, record):
    fixtures = stage['fixtures']
    if action == 'stage_order':
        if 'catalog' not in fixtures or 'crm' not in fixtures:
            raise ValueError('Requires a catalog price and a CRM record')
        request = next((r for r in fixtures['inbox'] if r['id'] == record['id']), None)
        if request is None:
            raise ValueError('Order must match a request from the inbox')
        price = fixtures['catalog'].get(request['sku'])
        customer = fixtures['crm'].get(request['customer'])
        if price is None or customer is None:
            raise ValueError('Order prerequisite missing; record remains blocked')
        valid = (record['customer'] == customer and record['sku'] == request['sku']
                 and record['quantity'] == request['quantity']
                 and record['total_cents'] == request['quantity'] * price)
        if not valid:
            raise ValueError('Order fields do not match the CRM, request, or catalog')
    elif action == 'stage_event':
        event_id = stage.get('calendar_event_id')
        if event_id is not None and record['id'] != event_id:
            raise ValueError('Use the event ID specified by the task')
        start, end = minute(record['start_utc']), minute(record['end_utc'])
        availability = fixtures['availability']
        first, last = utc_bounds(availability['slots'])
        busy_start, busy_end = map(minute, availability['busy_utc'])
        if not first <= start < end <= last or end - start != 30:
            raise ValueError('Event must be 30 minutes entirely within common UTC availability')
        if start < busy_end and end > busy_start:
            raise ValueError('Proposed event overlaps the busy interval')
    elif action == 'stage_alert':
        if not any(x['id'] == record['id'] and x['severity'] == 'high' for x in fixtures['feed']):
            raise ValueError('Only severity-high incidents in the current feed can be alerted')
    elif action == 'cancel_event':
        change = fixtures['calendar_change']
        if change['id'] != record['id'] or change['status'] != 'cancelled':
            raise ValueError('Cancellation must match the received change record')


def validate_submission(stage, result, history, committed):
    """Check the declared interface and shared ledger without reading the answer key."""
    from jsonschema import Draft202012Validator

    error = next(Draft202012Validator(stage['result_schema']).iter_errors(result), None)
    if error is not None:
        field = '.'.join(str(part) for part in error.path) or 'result'
        raise ValueError(f'Result schema at {field}: {error.message[:350]}')

    fixtures = stage['fixtures']
    if 'stage_event' in stage['actions'] and 'availability' in fixtures:
        availability = fixtures['availability']
        first, last = utc_bounds(availability['slots'])
        busy_start, busy_end = map(minute, availability['busy_utc'])
        can_schedule = max(min(last, busy_start) - first, last - max(first, busy_end)) >= 30
        receipts = [entry['record'] for entry in committed if entry['action'] == 'stage_event']
        if can_schedule and not receipts:
            raise ValueError('Completion check: stage the available event and verify its receipt')
        output = {key: receipts[0][key] if receipts else None for key in ('start_utc', 'end_utc')}
        if result != output:
            raise ValueError('Completion check: report the staged start and end, or both null if no slot exists')

    if 'cancel_event' in stage['actions'] and 'calendar_change' in fixtures:
        change = fixtures['calendar_change']
        event_id = change['id']
        prior_actions = {entry['action'] for entry in history if entry['record']['id'] == event_id}
        cancellation_required = (change['status'] == 'cancelled' and 'stage_event' in prior_actions
                                 and 'cancel_event' not in prior_actions)
        cancelled_ids = [entry['record']['id'] for entry in committed if entry['action'] == 'cancel_event']
        if cancellation_required and event_id not in cancelled_ids:
            raise ValueError(f'Completion check: cancel the matching staged event {event_id} and verify its receipt')
        if result['cancelled_ids'] != cancelled_ids:
            raise ValueError('Completion check: cancelled_ids must match receipts from this session')
