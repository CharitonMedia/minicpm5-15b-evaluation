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
