#!/usr/bin/env python3
"""Optional two-file standalone reference package, using the caller's init.sh."""
from pathlib import Path
import argparse
import sys
import zipfile

PACKAGE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE))
from tools.migration import patch_init


def package_example(binary, init_source, output):
    data = [('ff_rew_plus/ff_rew_plus', Path(binary).read_bytes()),
            ('jb_overlay/etc/init.sh', patch_init(init_source).encode())]
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, raw in data:
            info = zipfile.ZipInfo(name, (2026, 11, 28, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100755 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, raw)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--init', type=Path, required=True, help='Current compatible overlay init.sh')
    parser.add_argument('--binary', type=Path, default=PACKAGE/'build/ff_rew_plus')
    parser.add_argument('--out', type=Path, default=PACKAGE/'build/standalone-reference.zip')
    args = parser.parse_args()
    package_example(args.binary, args.init.read_text(), args.out)
    print(args.out)
