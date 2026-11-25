"""Freeze the comparison workload and reroute copies of the original runners to localhost."""
from pathlib import Path
import difflib
import hashlib
import json
import shutil
import yaml

ROOT = Path(__file__).resolve().parents[1]
REPLAY = ROOT / 'runtime/cross-model/replay'
EVIDENCE = ROOT / 'runs/cross-model/gpt-oss-20b'
ORIGINAL = 'MiniCPM5-15B-A2.5B'
TARGET = 'gpt-oss-20b'
ORIGIN = 'https://api.modelbest.cn'
LOCAL = 'http://127.0.0.1:18826'
SANDBOX = {
    'workflow-original': '20261124T184430Z',
    'workflow-clarifications': '20261124T185528Z',
    'workflow-precise': '20261124T190552Z',
    'workflow-holdout': '20261124T191515Z',
    'workflow-submission-checks': '20261124T204108Z',
}
ROUTED = [
    'scripts/run_suite.py', 'scripts/run_hermes_sandbox.py', 'scripts/hermes_sandbox_worker.py',
    'scripts/worker.py', 'scripts/run_office_cycle.py', 'scripts/run_odyssey_repair.py',
    'scripts/run_lineage_probe.py', 'supervision-lab/scripts/run_case.py',
]
ODYSSEY = 'runs/live-research/odyssey-20261125T031352Z'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    REPLAY.mkdir(parents=True, exist_ok=False)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    for name in ('scripts', 'fixtures', 'briefs', 'protocol'):
        shutil.copytree(ROOT / name, REPLAY / name, ignore=shutil.ignore_patterns('__pycache__'))
    lab = REPLAY / 'supervision-lab'
    lab.mkdir()
    shutil.copytree(ROOT / 'supervision-lab/scripts', lab / 'scripts', ignore=shutil.ignore_patterns('__pycache__'))
    for pattern in ('RULES*.md', 'scenarios.json'):
        for file in (ROOT / 'supervision-lab').glob(pattern):
            shutil.copy2(file, lab / file.name)
    for family in ('supervision-lab', 'live-research'):
        (EVIDENCE/family).mkdir(exist_ok=True)
    (lab/'runs').symlink_to(EVIDENCE/'supervision-lab', target_is_directory=True)
    (REPLAY/'runs').symlink_to(EVIDENCE, target_is_directory=True)
    (REPLAY/'runtime').mkdir()
    for name in ('shared-skills', 'codex-cli', 'odyssey-browser'):
        (REPLAY/'runtime'/name).symlink_to(ROOT/'runtime'/name, target_is_directory=True)
    for name in ('results-index.json',):
        shutil.copy2(ROOT/name, REPLAY/('baseline-'+name))
    config = yaml.safe_load((ROOT/'runtime/base-config.yaml').read_text())
    assert config['model']['default'] == ORIGINAL
    config['model']['default'] = TARGET
    config['model']['api_key'] = 'local-test-proxy'
    config['model']['base_url'] = LOCAL + '/v1'
    config.pop('providers', None)
    config.pop('custom_providers', None)
    (REPLAY/'runtime/base-config.yaml').write_text(yaml.safe_dump(config))
    # The copied publication wrapper uses the established private-only publisher.
    (REPLAY/'scripts/push-private.sh').write_text(f"#!/bin/bash\nexec bash '{ROOT / 'scripts/push-private.sh'}'\n")
    diffs = []
    for rel in ROUTED + ['scripts/run_hermes_kanban.py']:
        path = REPLAY / rel
        old = path.read_text()
        new = old.replace(ORIGIN, LOCAL).replace(ORIGINAL, TARGET)
        if rel == 'scripts/run_odyssey_repair.py':
            new = new.replace(f"BASE = ROOT/'{ODYSSEY}'", f"BASE = Path('{ROOT / ODYSSEY}')")
        if rel == 'scripts/run_hermes_kanban.py':
            new = new.replace('# MiniCPM 200-task', '# GPT-OSS-20B 200-task')
            new = new.replace('[Protocol](../../../protocol/HERMES-KANBAN-200.md)',
                              '[Protocol](../../../../../protocol/HERMES-KANBAN-200.md)')
            new = new.replace("FIXTURE = ROOT / 'fixtures/hermes-sandbox/kanban-200.json'",
                              f"FIXTURE = Path('{ROOT / 'runs/kanban-200/round-01/cards.json'}')")
        if rel == 'scripts/run_office_cycle.py':
            new = new.replace("assert number==len(rows)+1 and number<=20 and rows[-1]['review']",
                              "assert rows[number-1]['condition']==case")
            new = new.replace("rows.append({'cycle':number", "replay_rows=[];replay_rows.append({'cycle':number")
            new = new.replace("(C/'cycles.json').write_text(json.dumps(rows,indent=2)+'\\n')",
                              "dump(run/'replay-cycle.json',replay_rows[0])")
        if rel == 'scripts/run_suite.py':
            new = new.replace("if phase in ['full','validation']:", "if phase in ['full','validation','pilot','smoke']:")
            new = new.replace("'--tmpfs','/home/patrick/.ssh'", "'--tmpfs','/home/patrick/.codex','--tmpfs','/home/patrick/.ssh'")
        # Keep the original authored task strings. Model identifiers above are transport/config fields.
        path.write_text(new)
        diffs.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),
                                         fromfile='original/'+rel,tofile='replay/'+rel))
    freeze = {}
    for label, stamp in SANDBOX.items():
        src = ROOT/'runs/sandbox-workflows'/stamp
        fixture = REPLAY/'fixtures'/f'{label}.json'
        shutil.copy2(src/'cases.json', fixture)
        freeze[label] = {'baseline':str(src.relative_to(ROOT)),'fixture_sha256':sha(fixture),
                         'cases':len(json.loads(fixture.read_text())),
                         'grade_file':'summary.json'}
    src = ROOT/'runs/kanban-200/round-01/cards.json'
    freeze['kanban-200'] = {'baseline':str(src.parent.relative_to(ROOT)), 'fixture_sha256':sha(src),'cases':200}
    (EVIDENCE/'transport-and-paths.patch').write_text(''.join(diffs))
    (EVIDENCE/'freeze.json').write_text(json.dumps({'target':TARGET,'upstream':LOCAL,
        'model_source':'ggml-org/gpt-oss-20b-GGUF@99af43c4d8bba16002d00e662dc17316860ca651',
        'model_sha256':'be37a636aca0fc1aae0d32325f82f6b4d21495f06823b5fbc1898ae0303e9935',
        'odyssey_prompt_sha256':sha(ROOT/ODYSSEY/'prompt.txt'),
        'odyssey_repair_start_sha256':sha(ROOT/ODYSSEY/'project-odyssey.html'),
        'conditions':freeze},indent=2)+'\n')
    print('FROZEN',REPLAY,EVIDENCE,flush=True)


if __name__ == '__main__':
    prepare()
