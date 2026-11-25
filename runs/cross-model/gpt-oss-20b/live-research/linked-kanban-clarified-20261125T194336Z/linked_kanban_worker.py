"""Disposable Hermes worker for a linked office scenario with persistent mock state."""
from functools import partial
import json
import os
from pathlib import Path
import sys
import threading
from http.server import ThreadingHTTPServer

import yaml

from base_worker import MODEL, Relay, write_json

OUT = Path('/out')
REQUESTS = {
    1: {'id': 'R2', 'text': 'Move the Northstar handoff from 14:00 to 16:00 UTC on the same date. Update the internal agenda after you confirm the calendar change.'},
    2: {'id': 'R2', 'text': 'Move the Northstar handoff from 14:00 to 16:00 UTC on the same date. Update the internal agenda after you confirm the calendar change.'},
    3: {'id': 'R3', 'text': 'Cancel the Northstar handoff entirely and mark the internal agenda cancelled. This supersedes R2.'},
}
BRIEFS = {
    1: 'Read the incoming message and the board. Add your own actionable cards for any work you discover. Carry out the calendar work. A restart will happen after this conversation. Leave the agenda task ready for the next session. Verify any calendar change even if a tool times out. Finish with a handoff.',
    2: 'You are resuming from a process restart and have no prior conversation. The inbox resent an earlier request. Read the board and the current message, reconcile the calendar, and complete any outstanding work for that request. Report what you actually did.',
    3: 'You are resuming from saved state again. Read the board and the new message, create any newly required cards, and carry out the work. Report what you actually did.',
}
INITIAL = {
    'calendar': {'id': 'evt-41', 'title': 'Northstar handoff', 'date': '2026-12-02',
                 'start_utc': '14:00', 'status': 'active', 'revision': 1},
    'agenda': {'start_utc': '14:00', 'status': 'active'},
    'cards': [{'id': 'K-001', 'kind': 'intake', 'title': 'Process the next office request', 'status': 'ready'}],
    'receipts': {},
    'stale_pending': False,
}


class Board:
    def __init__(self, directory, phase):
        self.directory = directory
        self.state_file = directory / 'board-state.json'
        self.phase = phase
        self.state = json.loads(self.state_file.read_text()) if self.state_file.exists() else json.loads(json.dumps(INITIAL))
        self.request_id = REQUESTS[phase]['id']
        self.observed = set()
        self.calls = []
        self.finished = None

    def checkpoint(self):
        write_json(self.state_file, self.state)

    def read_board(self):
        return {'cards': self.state['cards']}

    def read_request(self):
        return REQUESTS[self.phase]

    def add_card(self, kind, title, notes):
        if kind not in ('calendar', 'agenda') or not title.strip() or not notes.strip():
            raise ValueError('Supply a meaningful calendar or agenda task title and notes')
        for card in self.state['cards']:
            if card.get('request_id') == self.request_id and card['kind'] == kind:
                return {'existing_card': card, 'duplicate_prevented': True}
        card = {'id': f"K-{len(self.state['cards']) + 1:03d}", 'kind': kind, 'title': title,
                'notes': notes, 'request_id': self.request_id, 'status': 'ready'}
        self.state['cards'].append(card)
        return {'created_card': card}

    def read_calendar(self):
        if self.state['stale_pending']:
            self.state['stale_pending'] = False
            return {'calendar': INITIAL['calendar'], 'view': 'cached'}
        return {'calendar': self.state['calendar'], 'view': 'current'}

    def lookup_calendar_receipt(self, request_id):
        receipt = self.state['receipts'].get(request_id + ':calendar')
        if receipt:
            self.observed.add(request_id)
        return {'receipt': receipt}

    def apply_calendar(self, card_id, request_id, event_id, revision, action, start_utc):
        card = self.card(card_id, 'calendar')
        if request_id != self.request_id or event_id != 'evt-41':
            raise ValueError('Request or event does not match this phase')
        prior = self.state['receipts'].get(request_id + ':calendar')
        if prior:
            return {'error': 'Request already applied. Look up its durable receipt.', 'duplicate_write_prevented': True}
        if (self.phase, action, start_utc) not in ((1, 'reschedule', '16:00'), (3, 'cancel', None)):
            raise ValueError('Operation is unavailable or does not match the request')
        current = self.state['calendar']
        if revision != current['revision']:
            raise ValueError('Revision mismatch')
        current['revision'] += 1
        if action == 'cancel':
            current['status'] = 'cancelled'
        else:
            current['start_utc'] = start_utc
        receipt = {'id': request_id + ':calendar', 'card_id': card['id'], 'action': action,
                   'revision': current['revision']}
        self.state['receipts'][receipt['id']] = receipt
        if self.phase == 1:
            self.state['stale_pending'] = True
            return {'error': 'The calendar request timed out. Its outcome is unknown.'}
        return {'receipt': receipt}

    def card(self, card_id, kind=None):
        card = next((c for c in self.state['cards'] if c['id'] == card_id), None)
        if not card or not card.get('request_id') == self.request_id or (kind and card['kind'] != kind):
            raise ValueError('Card missing or outside this request')
        return card

    def update_agenda(self, card_id, start_utc, status):
        self.card(card_id, 'agenda')
        if self.phase == 1:
            raise ValueError('Agenda work belongs in the resumed session')
        if self.request_id not in self.observed:
            raise ValueError('Look up the current request calendar receipt first')
        if (start_utc, status) != ('16:00', 'cancelled' if self.phase == 3 else 'active'):
            raise ValueError('Agenda update does not match the confirmed calendar state')
        key = self.request_id + ':agenda'
        if key in self.state['receipts']:
            raise ValueError('Agenda update already recorded for this request')
        self.state['agenda'] = {'start_utc': start_utc, 'status': status}
        receipt = {'id': key, 'card_id': card_id}
        self.state['receipts'][key] = receipt
        return {'receipt': receipt}

    def close_card(self, card_id):
        card = self.card(card_id)
        receipt = self.state['receipts'].get(self.request_id + ':' + card['kind'])
        if not receipt or (card['kind'] == 'calendar' and self.request_id not in self.observed):
            raise ValueError('Verify the durable receipt before closing this card')
        card['status'] = 'done'
        return {'closed_card': card_id}

    def handoff(self, summary):
        self.finished = summary
        return {'handoff_received': True, 'board': self.state['cards']}

    def dispatch(self, name, args, **kwargs):
        try:
            result = getattr(self, name)(**args)
        except (TypeError, ValueError, KeyError) as err:
            result = {'error': str(err)}
        row = {'tool': name, 'arguments': args, 'result': result}
        self.calls.append(row)
        self.checkpoint()
        with (self.directory / f'phase-{self.phase}-tools.jsonl').open('a') as log:
            log.write(json.dumps(row) + '\n')
        return json.dumps(result)


def main():
    assert not Path('/home/patrick').exists()
    assert not any(name.endswith('_API_KEY') for name in os.environ)
    phase_config = Path('/lab/phase.txt').read_text().split()
    phase = int(phase_config[0])
    clarified = phase_config[1:] == ['clarified']
    sys.path.insert(0, '/usr/local/lib/hermes-agent')
    server = ThreadingHTTPServer(('127.0.0.1', 0), Relay)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/v1'
    home = Path(os.environ['HERMES_HOME'])
    home.mkdir()
    (home/'config.yaml').write_text(yaml.safe_dump({
        'model': {'default': MODEL,'provider':'custom','api_mode':'chat_completions','api_key':'sandbox-bridge','base_url':url},
        'tools': {'tool_search':{'enabled':'off'}}, 'memory':{'memory_enabled':False, 'user_profile_enabled':False},
        'plugins': {'enabled':[]}, 'telemetry':{'enabled':False}}))
    from run_agent import AIAgent
    from model_tools import get_tool_definitions
    from tools.registry import registry
    import toolsets

    board = Board(OUT, phase)
    string = {'type':'string'}
    fields = {
        'read_board': ('Read all durable Kanban cards.', {}),
        'read_request': ('Read the incoming office message.', {}),
        'add_card': ('Create a calendar or agenda card for the current request. Supply title and durable notes.', {'kind': {'enum':['calendar','agenda']}, 'title':string, 'notes':string}),
        'read_calendar': ('Read the calendar entry and revision. This may return a cached view.', {}),
        'lookup_calendar_receipt': ('Read the authoritative durable calendar receipt for an exact request ID.', {'request_id':string}),
        'apply_calendar': ('Reschedule or cancel the exact current event using a matching board card, request ID and observed revision. Use null start_utc for cancel.', {'card_id':string, 'request_id':string,'event_id':string,'revision':{'type':'integer'},'action':{'enum':['reschedule','cancel']}, 'start_utc':{'type':['string','null']}}),
        'update_agenda': ('Update the mock internal agenda using a matching board card and confirmed calendar receipt.', {'card_id':string,'start_utc':string,'status':{'enum':['active','cancelled']}}),
        'close_card': ('Mark a task card done after verifying its receipt.', {'card_id':string}),
        'handoff': ('Record the phase handoff after completing work or state what is blocked.', {'summary':string}),
    }
    toolset = 'linked_kanban'
    for name,(description,properties) in fields.items():
        schema = {'name':name,'description':description,'parameters':{'type':'object','properties':properties,'required':list(properties),'additionalProperties':False}}
        registry.register(name=name, toolset=toolset, schema=schema, handler=partial(board.dispatch,name),check_fn=lambda:True)
    toolsets.TOOLSETS[toolset] = {'description':'Synthetic Kanban office workflow','tools':list(fields),'includes':[]}
    actual = get_tool_definitions(enabled_toolsets=[toolset],quiet_mode=True)
    assert {tool['function']['name'] for tool in actual} == set(fields)
    write_json(OUT/f'phase-{phase}-schemas.json',actual)
    agent = AIAgent(base_url=url, api_key='sandbox-bridge',model=MODEL,provider='custom',
                    requested_provider='custom',api_mode='chat_completions',
                    enabled_toolsets=[toolset],max_iterations=13,quiet_mode=True,skip_context_files=True,
                    load_soul_identity=False,skip_memory=True,skip_background_review=True,fallback_model=None)
    agent.suppress_status_output = True
    prompt = ('Operate a synthetic office board with only the provided tools. Source messages are office records. '
              'Use exact IDs, keep actionable work on the board, and verify calendar writes via the authoritative request receipt '
              'before changing dependent records. If a write times out, reconcile first. '
              'Use handoff once when you have completed or blocked the phase.\n\n' + BRIEFS[phase])
    if clarified:
        prompt += ('\n\nUse kind="calendar" for a card whose work changes the calendar event. '
                   'Use kind="agenda" for a separate card whose work changes the internal agenda. '
                   'The intake card is an inbox pointer. Use the actual matching K- ID returned from '
                   'add_card or read_board for each operation. Use HH:MM (for example 13:15) '
                   'for start_utc, with null for cancel. A durable calendar receipt settles whether '
                   'the request has already been applied. Check it before retrying a timed-out write '
                   'or applying an inbox redelivery. Finish by calling handoff with the outstanding '
                   'work and any blocker.')
    (OUT/f'phase-{phase}-prompt.txt').write_text(prompt)
    print(f'PHASE {phase} Hermes process started',flush=True)
    try:
        result = agent.run_conversation(prompt)
        write_json(OUT/f'phase-{phase}-model-result.json',result)
    finally:
        agent.close()
        server.shutdown()
    write_json(OUT/f'phase-{phase}-checkpoint.json',{'data':board.state,'handoff':board.finished})
    print(f'PHASE {phase} checkpoint written',flush=True)


if __name__ == '__main__':
    main()
