#!/usr/bin/env python3
"""Build the frozen ARM launcher from source, without an OPPO firmware file."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))
FROZEN_SHA = '53a490cf365419d392ad7e077aad3e9ac6a31704b8697cc2058fef20a42e6667'


def build(output, allow_modified=False):
    from src.assembler import executable
    from src.patches import SHA, patches, records, copy_sites
    generated = '\n'.join(' .word 0x%08x,0x%08x,0x%08x' % row for row in records)
    generated += '\n .word 0,0,0\n'
    template = (PACKAGE/'src/launcher.S').read_text()
    if template.count('@@PATCH_RECORDS@@') != 1:
        raise ValueError('Patch record marker missing/duplicated')
    source = template.replace('@@PATCH_RECORDS@@', generated)
    binary, symbols = executable(source)
    digest = hashlib.sha256(binary).hexdigest()
    if not allow_modified and digest != FROZEN_SHA:
        raise ValueError('Build differs from the reference FF/REW+ executable; inspect changes or use --allow-modified')
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output/'ff_rew_plus').write_bytes(binary)
    (output/'ff_rew_plus').chmod(0o755)
    (output/'launcher.generated.S').write_text(source)
    contract = dict(version='2.0.0', source_sha256=SHA, patches=patches,
                    word_records=records, symbols=symbols, copy_sites=copy_sites)
    (output/'contract.json').write_text(json.dumps(contract, indent=2)+'\n')
    print('Built %d bytes; %d patches; %d guarded words; SHA256 %s' %
          (len(binary), len(patches), len(records), digest))
    return contract


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=PACKAGE/'build')
    parser.add_argument('--allow-modified', action='store_true')
    args = parser.parse_args()
    build(args.out, args.allow_modified)
