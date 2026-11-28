"""Strict reader for the small original-code excerpt fixture."""
import hashlib
import json
from pathlib import Path


class Original:
    def __init__(self, path):
        value = json.loads(Path(path).read_text())
        self.source_sha256 = value['source_sha256']
        self.source_size_bytes = value['source_size_bytes']
        self.chunks = []
        last = 0
        for row in value['chunks']:
            address = row['address']
            raw = bytes.fromhex(row['hex'])
            if address < last or hashlib.sha256(raw).hexdigest() != row['sha256']:
                raise ValueError('Invalid/overlapping original excerpt')
            self.chunks.append((address, raw))
            last = address + len(raw)

    def read(self, address, size):
        for start, raw in self.chunks:
            if start <= address and address + size <= start + len(raw):
                return raw[address-start:address-start+size]
        raise ValueError('Address outside excerpt: %08x + %d' % (address, size))

    def word(self, address):
        return int.from_bytes(self.read(address, 4), 'little')
