#!/usr/bin/env python3
"""Build and run the host checks; never connects to a player."""
from pathlib import Path
import subprocess
import sys
import json
import re

root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root/'tools/build.py')], cwd=root, check=True)
result=subprocess.run([sys.executable, '-m', 'unittest', 'discover',
                       '-s', 'tests', '-v'], cwd=root)
if result.returncode:raise SystemExit(result.returncode)
header=(root/'include/ffrew_ru65_patch.h').read_text()
rows=[[int(x,16) for x in m] for m in re.findall(
    r'\{0x([0-9a-f]+)u, 0x([0-9a-f]+)u, 0x([0-9a-f]+)u\}',header)]
if rows!=json.loads((root/'build/contract.json').read_text())['word_records']:
    raise SystemExit('C integration header is stale: run tools/export_c.py')
subprocess.run(['sh','-n',str(root/'examples/integration/run-real-player.example.sh')],check=True)
print('PASS: C integration header equals all native word records; example shell syntax')
