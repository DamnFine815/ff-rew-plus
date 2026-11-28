"""Readable derivation of the frozen FF/REW+ code patches and word guards.

The input is a small original-code excerpt fixture, never a complete player ELF.
Both five-code immediate sequences and display routing must change together.
"""
from pathlib import Path
import json,struct
from .original import Original
from .assembler import link
PACKAGE=Path(__file__).resolve().parents[1]
p=Original(PACKAGE/'data/original_excerpt.json')
SHA='14ddec6211280017bf611633706778760978a8a433f4bb1f388cc83c14654c18'
assert p.source_sha256==SHA
C=json.loads((PACKAGE/'data/p89_reference.json').read_text())
patches=[]
def add(name,address,new):
    patches.append(dict(name=name,address=address,original=p.read(address,len(new)).hex(),patched=new.hex()))
def bl(src,dst,link=True):
    d=dst-(src+4);assert d%2==0 and -(1<<24)<=d<(1<<24)
    sign=d>>24&1;j1=1^(d>>23&1)^sign;j2=1^(d>>22&1)^sign
    return struct.pack('<HH',0xf000|(sign<<10)|((d>>12)&1023),(0xd000 if link else 0x9000)|(j1<<13)|(j2<<11)|((d>>1)&2047))

# Both original allocators are byte-identical apart from their relative malloc
# calls. Share the REW allocator, using the vacated FF body for a bounded copy.
assert p.read(0x14e990,10)==p.read(0x14e9be,10)
assert p.read(0x14e99e,32)==p.read(0x14e9cc,32)
helper,_=link('''.syntax unified
.thumb
.text
copy_five:
 cmp r2,#20
 bne fallback
 movs r2,#7
 str r2,[r0,#0]
 movs r2,#8
 str r2,[r0,#4]
 movs r2,#11
 str r2,[r0,#8]
 movs r2,#15
 str r2,[r0,#12]
 movs r2,#16
 str r2,[r0,#16]
 bx lr
fallback:
 ldr r3,memcpy_target
 bx r3
.balign 4
memcpy_target: .word 0x0077b9d8
''',0x14e994)
assert len(helper)<=42
add('SHARED_FIVE_AND_COPY',0x14e990,(bl(0x14e990,0x14e9be,False)+helper).ljust(46,b'\0'))
malloc_call=p.read(0x14e9c8,4)
creator,_=link('''.syntax unified
.thumb
.text
create_five:
 push {r3,r4,r5,lr}
 movs r4,#5
 mov r5,r0
 strb r4,[r1]
 movs r0,#20
 .byte '''+','.join(map(str,malloc_call))+'''
 str r0,[r5]
 cbz r0,failed
 movs r2,#7
 str r2,[r0,#0]
 movs r2,#8
 str r2,[r0,#4]
 movs r2,#11
 str r2,[r0,#8]
 movs r2,#15
 str r2,[r0,#12]
 movs r2,#16
 str r2,[r0,#16]
 movs r0,#0
 pop {r3,r4,r5,pc}
failed:
 subs r0,#3
 pop {r3,r4,r5,pc}
''',0x14e9be)
assert len(creator)==46
add('CREATE_FIVE_NATIVE',0x14e9be,creator)
# Only fast FF/REW copies; retain all slow, scan and other memcpy calls.
copy_sites=(0x14f36c,0x14f3c8,0x14f4a6,0x14f508,0x14f5d8,0x14f63a,
            0x14f726,0x14f788,0x14f86c,0x14f8e0,0x14f9e6,0x14fa60)
for i,a in enumerate(copy_sites):add('COPY_FAST_'+str(i),a,bl(a,0x14e994))

# Native code selection is P89's proven dispatch. Address original ordinal
# slots directly, so no GUI pointer aliases or language snapshot are needed.
for row in C['patches']:
    new=bytearray.fromhex(row['patched']);a=row['address']
    if a==0x8fc266:
        assert new[16:20].hex()=='38324432';new[16:20]=bytes.fromhex('5c326832')
    elif a==0x8fc370:
        assert new[16:20].hex()=='00320c32';new[16:20]=bytes.fromhex('24323032')
    elif a in (0x94cf62,0x94d024):
        assert new[14:18].hex()=='38334433';new[14:18]=bytes.fromhex('5c336833')
    add(row['tag'],a,new)
for name,a,new in (
 ('FF_TEXT_16_BASE',0x8fc28e,'02f53e52'),('FF_TEXT_16_SLOT',0x8fc292,'3832'),
 ('FF_TEXT_32_SLOT',0x8fc29e,'0432'),
 ('REW_TEXT_16_SLOT',0x8fc39a,'0032'),('REW_TEXT_32_SLOT',0x8fc3a6,'0c32'),
 ('FF_GUI_16_BASE',0x94cf82,'03f53e53'),('FF_GUI_16_SLOT',0x94cf86,'3833'),
 ('FF_GUI_32_SLOT',0x94cf90,'0433'),
 ('REW_GUI_16_BASE',0x94d044,'03f53e53'),('REW_GUI_16_SLOT',0x94d048,'3833'),
 ('REW_GUI_32_SLOT',0x94d052,'0433')):add(name,a,bytes.fromhex(new))

words={}
for row in patches:
    a=row['address'];new=bytes.fromhex(row['patched'])
    for i,b in enumerate(new):
        aligned=(a+i)&~3
        old,buf=words.setdefault(aligned,(p.read(aligned,4),bytearray(p.read(aligned,4))))
        assert buf[(a+i)%4]==old[(a+i)%4],('overlap',row['name'],hex(a+i))
        buf[(a+i)%4]=b

# Read-only guards identify this layout and preserve P89's original rate data.
# The on-disk player and all its hashes remain unchanged by this loader.
guards=[(0x8000,52)]
for r in C['rate_guards']:
    a=r['address'];raw=bytes.fromhex(r['original'])
    assert p.read(a,len(raw))==raw
    guards.append((a,len(raw)))
for a,n in guards:
    for w in range(a&~3,(a+n+3)&~3,4):words.setdefault(w,(p.read(w,4),bytearray(p.read(w,4))))
records=[(a,struct.unpack('<I',v[0])[0],struct.unpack('<I',v[1])[0]) for a,v in sorted(words.items())]
