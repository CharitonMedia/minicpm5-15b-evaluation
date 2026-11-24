#!/usr/bin/env bash
set -euo pipefail
exec 9>/home/patrick/benchmarks/minicpm5-15b-evaluation/runtime/github-push.lock
flock 9
cd /home/patrick/benchmarks/minicpm5-15b-evaluation
python3 - <<'PY'
from pathlib import Path
import re
root=Path('.')
bad=[]
for p in root.rglob('*'):
 if not p.is_file() or 'runtime' in p.parts or '.git' in p.parts:continue
 try:s=p.read_text()
 except UnicodeError:continue
 if re.search(r'\b(?:sk-live-|gh[pousr]_)[A-Za-z0-9_-]{15,}',s):bad.append(str(p))
if bad:raise SystemExit('Credential scan blocked push: '+', '.join(bad))
PY
# Verify the destination privacy before transferring evidence.
ssh -o BatchMode=yes patrick@100.114.67.44 'test "$(gh api repos/pattalkslaw-del/minicpm5-15b-evaluation --jq .private)" = true'
rsync -a --exclude=runtime/ --exclude=.git/ --exclude=__pycache__/ --exclude=*.pyc ./ patrick@100.114.67.44:/home/patrick/research/minicpm5-15b-evaluation/
ssh -o BatchMode=yes patrick@100.114.67.44 'cd /home/patrick/research/minicpm5-15b-evaluation && git add . && if ! git diff --cached --quiet; then git -c user.name="Patrick Nolan" -c user.email="pnolan@nemolegal.com" commit -m "Preserve MiniCPM evaluation fixtures and run evidence"; fi && git push -u origin HEAD:main'
