#!/usr/bin/env python3
"""Read-only provenance and relocation audit of an owner-supplied original ELF."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]


def audit(path):
    data = Path(path).read_bytes()
    fixture = json.loads((PACKAGE/'data/original_excerpt.json').read_text())
    if hashlib.sha256(data).hexdigest() != fixture['source_sha256']:
        raise ValueError('Original player SHA-256 mismatch')
    if len(data) != fixture['source_size_bytes'] or data[:7] != b'\x7fELF\x01\x01\x01':
        raise ValueError('Original ELF size/class/endian mismatch')
    off = struct.unpack_from('<I', data, 28)[0]
    step, count = struct.unpack_from('<HH', data, 42)
    segments = [struct.unpack_from('<8I', data, off+i*step) for i in range(count)]
    def read(address, size):
        for row in segments:
            kind, fileoff, va, pa, filesz, memsz, flags, align = row
            if kind == 1 and va <= address and address+size <= va+filesz:
                return data[fileoff+address-va:fileoff+address-va+size]
        raise ValueError('Address not file-backed: %08x' % address)
    for chunk in fixture['chunks']:
        raw = bytes.fromhex(chunk['hex'])
        if read(chunk['address'], len(raw)) != raw:
            raise ValueError('Original excerpt mismatch at %08x' % chunk['address'])
    contract = json.loads((PACKAGE/'build/contract.json').read_text())
    for address, old, new in contract['word_records']:
        if int.from_bytes(read(address, 4), 'little') != old:
            raise ValueError('Original word mismatch at %08x' % address)
    spans = [(row['address'], row['address']+len(bytes.fromhex(row['patched'])))
             for row in contract['patches']]
    off = struct.unpack_from('<I', data, 32)[0]
    step, count = struct.unpack_from('<HH', data, 46)
    for i in range(count):
        section = struct.unpack_from('<10I', data, off+i*step)
        if section[1] != 9:
            continue
        for at in range(section[4], section[4]+section[5], section[9]):
            address, info = struct.unpack_from('<II', data, at)
            if any(lo <= address < hi for lo, hi in spans):
                raise ValueError('ELF relocation intersects a changed instruction span')
    print('PASS: source SHA-256, size, excerpts, %d original words, relocation separation' %
          len(contract['word_records']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('player', type=Path)
    args = parser.parse_args()
    audit(args.player)
