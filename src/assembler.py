"""Assemble freestanding ARM/Thumb source with the installed LLVM backend.

No downloaded compiler, C runtime, or external link dependencies. The small
linker accepts only local absolute symbols and ARM branch relocations.
"""
import ctypes as C
import ctypes.util
import struct
import os

library = os.environ.get('FFREW_LLVM_LIB')
if not library:
    library = next((name for version in (22, 21, 20, 19, 18, 17)
                    if (name := ctypes.util.find_library('LLVM-'+str(version)))), None)
if not library:
    raise RuntimeError('LLVM shared library not found; install libLLVM or set FFREW_LLVM_LIB')
L = C.CDLL(library)
for part in ('TargetInfo', 'Target', 'TargetMC', 'AsmPrinter', 'AsmParser'):
    getattr(L, 'LLVMInitializeARM'+part)()

def api(name, restype, *args):
    f=getattr(L,name); f.restype=restype; f.argtypes=list(args); return f

ptr=C.c_void_p; u=C.c_uint; s=C.c_char_p
ctx=api('LLVMContextCreate',ptr)()
parse=api('LLVMParseIRInContext',C.c_int,ptr,ptr,C.POINTER(ptr),C.POINTER(s))
buf=api('LLVMCreateMemoryBufferWithMemoryRangeCopy',ptr,s,C.c_size_t,s)
target=api('LLVMGetTargetFromTriple',C.c_int,s,C.POINTER(ptr),C.POINTER(s))
tm=api('LLVMCreateTargetMachine',ptr,ptr,s,s,s,C.c_int,C.c_int,C.c_int)
emit=api('LLVMTargetMachineEmitToMemoryBuffer',C.c_int,ptr,ptr,C.c_int,C.POINTER(s),C.POINTER(ptr))
start=api('LLVMGetBufferStart',ptr,ptr); size=api('LLVMGetBufferSize',C.c_size_t,ptr)

def object_bytes(source):
    raw=source.encode().replace(b'\\',b'\\5C').replace(b'"',b'\\22').replace(b'\n',b'\\0A')
    ir=b'target triple = "armv7-none-linux-gnueabi"\nmodule asm "'+raw+b'"\n'
    module=ptr(); err=s()
    if parse(ctx,buf(ir,len(ir),b'assembly'),C.byref(module),C.byref(err)): raise ValueError(err.value)
    t=ptr()
    if target(b'armv7-none-linux-gnueabi',C.byref(t),C.byref(err)): raise ValueError(err.value)
    machine=tm(t,b'armv7-none-linux-gnueabi',b'cortex-a9',b'',2,0,0)
    result=ptr()
    if emit(machine,module,1,C.byref(err),C.byref(result)): raise ValueError(err.value)
    return C.string_at(start(result),size(result))

def link(source, base):
    data=object_bytes(source)
    assert data[:7]==b'\x7fELF\x01\x01\x01'
    shoff=struct.unpack_from('<I',data,32)[0]
    shsize,n,strings=struct.unpack_from('<HHH',data,46)
    sections=[struct.unpack_from('<10I',data,shoff+i*shsize) for i in range(n)]
    names=sections[strings]; names=data[names[4]:names[4]+names[5]]
    def z(raw,i): return raw[i:raw.index(0,i)].decode()
    indexes={z(names,h[0]):i for i,h in enumerate(sections)}
    ti=indexes['.text']; text=sections[ti]
    code=bytearray(data[text[4]:text[4]+text[5]])
    symbols={}; symentries=[]
    if '.symtab' in indexes:
        h=sections[indexes['.symtab']]; namesh=sections[h[6]]
        snames=data[namesh[4]:namesh[4]+namesh[5]]
        for o in range(h[4],h[4]+h[5],h[9]):
            no,value,length,info,other,sec=struct.unpack_from('<IIIBBH',data,o)
            symentries.append((value,sec))
            name=z(snames,no)
            if name and sec==ti: symbols[name]=base+value
    for h in sections:
        if h[1]!=9: continue
        assert h[7]==ti, 'only text relocations permitted'
        for o in range(h[4],h[4]+h[5],8):
            off,info=struct.unpack_from('<II',data,o); typ=info&255; sym=info>>8
            value,sec=symentries[sym]; assert sec==ti,(typ,sec)
            word=struct.unpack_from('<I',code,off)[0]
            if typ==2: word=(word+base+value)&0xffffffff
            elif typ in (28,29):
                delta=word&0xffffff
                if delta&0x800000:delta-=0x1000000
                delta=delta*4+value-off
                assert delta%4==0 and -33554432<=delta<33554432
                word=(word&0xff000000)|((delta//4)&0xffffff)
            else: raise ValueError(('unsupported relocation',typ,off))
            struct.pack_into('<I',code,off,word)
    return bytes(code),symbols

def executable(source):
    base=0x10000; offset=0x1000
    code,symbols=link(source,base+offset)
    ident=b'\x7fELF\x01\x01\x01'+bytes(9)
    header=struct.pack('<16sHHIIIIIHHHHHH',ident,2,40,1,symbols['_start'],52,0,0x05000200,52,32,1,0,0,0)
    ph=struct.pack('<8I',1,0,base,base,offset+len(code),offset+len(code),7,4096)
    return (header+ph).ljust(offset,b'\0')+code,symbols

if __name__=='__main__':
    from pathlib import Path
    code,symbols=link('.syntax unified\n.arm\n.text\n_start: mov r0,#0\n mov r7,#1\n svc #0\n',0x11000)
    print(code.hex(),symbols)
