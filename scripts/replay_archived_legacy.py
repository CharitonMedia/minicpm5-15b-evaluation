"""Replay only previously graded legacy episodes using their saved prompts and fixtures."""
import json
from pathlib import Path
from run_suite import ROOT, run_one


def main():
    original = ROOT.parents[2]
    index = json.loads((ROOT/'baseline-results-index.json').read_text())
    cases = {c['id']: c for c in json.loads((ROOT/'protocol/cases.json').read_text())}
    for entry in index:
        phase, replicate, case_id = entry['run'].split('/')
        case = cases.get(case_id, {'id':case_id, 'brief':'', 'fixtures':[]})
        archived = original/'runs'/entry['run']
        assert (archived/'prompts.json').exists(), archived
        run_one(case, phase, int(replicate[1:]))


if __name__=='__main__':
    main()
