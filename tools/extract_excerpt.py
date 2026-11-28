#!/usr/bin/env python3
"""Extract explicitly reviewed VA ranges from a local ARM ELF for porting."""
from pathlib import Path
import argparse, hashlib, json, struct

def extract(player, ranges, output):
    data=Path(player).read_bytes()
    if data[:7]!=b'\x7fELF\x01\x01\x01' or struct.unpack_from('<H',data,18)[0]!=40:
        raise ValueError('Expected a little-endian ELF32 ARM input')
    off=struct.unpack_from('<I',data,28)[0];step,count=struct.unpack_from('<HH',data,42)
    segments=[struct.unpack_from('<8I',data,off+i*step) for i in range(count)]
    def read(a,n):
        for kind,f,va,pa,filesz,memsz,flags,align in segments:
            if kind==1 and va<=a and a+n<=va+filesz:return data[f+a-va:f+a-va+n]
        raise ValueError('Range is not completely file-backed: %08x + %d'%(a,n))
    chunks=[];end=0
    for row in sorted(ranges,key=lambda r:r['address']):
        a=row['address'];n=row['size']
        if n<=0 or a<end:raise ValueError('Empty or overlapping ranges')
        raw=read(a,n);chunks.append(dict(address=a,hex=raw.hex(),sha256=hashlib.sha256(raw).hexdigest()));end=a+n
    result=dict(source_sha256=hashlib.sha256(data).hexdigest(),source_size_bytes=len(data),
                purpose='Reviewed original excerpts for patch generation and host checks',chunks=chunks)
    Path(output).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('player',type=Path)
    parser.add_argument('--ranges',type=Path,required=True,help='JSON list of {address,size}, using VAs')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();extract(args.player,json.loads(args.ranges.read_text()),args.out)
