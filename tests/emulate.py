"""Small deterministic ARM/Thumb runner for this freestanding launcher.

Runs real assembled instructions. Linux and allocator calls are explicit
boundaries; this is not a device, decoder, kernel, or instruction-cache test.
"""
import struct
MASK=0xffffffff
class Memory:
    def __init__(self,original=None):self.bytes={};self.original=original
    def read(self,a,n):
        try:base=self.original.read(a,n) if self.original else bytes(n)
        except ValueError:base=bytes(n)
        return bytes(self.bytes.get(a+i,base[i]) for i in range(n))
    def write(self,a,b):
        for i,x in enumerate(b):self.bytes[a+i]=x
    def u(self,a,n=4):return int.from_bytes(self.read(a,n),'little')
    def put(self,a,x,n=4):self.write(a,(x&((1<<(n*8))-1)).to_bytes(n,'little'))
    def string(self,a):
        raw=[]
        for i in range(8192):
            b=self.u(a+i,1)
            if not b:return bytes(raw).decode()
            raw.append(b)
        raise AssertionError('unterminated string')

class CPU:
    def __init__(self,mem,pc,syscall=None):
        self.m=mem;self.r=[0]*16;self.r[15]=pc;self.N=self.Z=self.C=self.V=False
        self.thumb=False;self.syscall=syscall;self.steps=0;self.done=False;self.exit=None;self.external={}
    def reg(self,n):return self.r[n] if n!=15 else self.r[15]+(4 if self.thumb else 8)
    def condition(self,n):
        return (self.Z,not self.Z,self.C,not self.C,self.N,not self.N,self.V,not self.V,
                self.C and not self.Z,not self.C or self.Z,self.N==self.V,self.N!=self.V,
                not self.Z and self.N==self.V,self.Z or self.N!=self.V,True,False)[n]
    def flags(self,v):self.N=bool(v&0x80000000);self.Z=(v&MASK)==0
    def arithmetic(self,a,b,subtract):
        v=a-b if subtract else a+b
        self.C=a>=b if subtract else v>MASK
        self.V=bool(((a^b)&(a^v)&0x80000000) if subtract else (~(a^b)&(a^v)&0x80000000))
        self.flags(v&MASK);return v&MASK
    def branch(self,v):self.thumb=bool(v&1);self.r[15]=v&~1
    def run(self,limit=1000000,stop=None):
        while not self.done and (stop is None or self.r[15]!=stop):
            assert self.steps<limit,('step limit',hex(self.r[15]))
            self.steps+=1
            if self.r[15] in self.external:self.external[self.r[15]](self);continue
            if self.thumb:self.step_thumb();continue
            self.step_arm()
        return self.exit
    def step_arm(self):
        pc=self.r[15];w=self.m.u(pc);nextpc=pc+4
        if not self.condition(w>>28):self.r[15]=nextpc;return
        if w&0x0f000000==0x0f000000:
            assert self.syscall;self.syscall(self)
        elif w&0x0ffffff0==0x012fff10:
            self.branch(self.reg(w&15));return
        elif w&0x0e000000==0x0a000000:
            d=w&0xffffff;d-=0x1000000 if d&0x800000 else 0
            if w&0x1000000:self.r[14]=pc+4
            nextpc=pc+8+4*d
        elif w&0x0ff00000==0x03000000:
            self.r[w>>12&15]=((w>>4)&0xf000)|(w&0xfff)
        elif w&0x0e000000==0x08000000:
            base=w>>16&15;regs=[i for i in range(16) if w>>i&1];a=self.reg(base)
            up=bool(w&0x800000);pre=bool(w&0x1000000)
            first=a+(4 if pre else 0) if up else a-4*len(regs)+(0 if pre else 4)
            for i,n in enumerate(regs):
                if w&0x100000:
                    value=self.m.u(first+4*i)
                    if n==15:self.branch(value);nextpc=self.r[15]
                    else:self.r[n]=value
                else:self.m.put(first+4*i,self.reg(n))
            if w&0x200000:self.r[base]=(a+(4*len(regs) if up else -4*len(regs)))&MASK
        elif w&0x0e000090==0x00000090 and w&0x60:
            assert w&0x100000 and w&0x60==0x20,('halfword op',hex(w))
            base=w>>16&15;rd=w>>12&15;a=self.reg(base)
            off=((w>>4)&0xf0)|(w&15) if w&0x400000 else self.reg(w&15)
            changed=(a+(off if w&0x800000 else -off))&MASK
            addr=changed if w&0x1000000 else a
            self.r[rd]=self.m.u(addr,2)
            if not w&0x1000000 or w&0x200000:self.r[base]=changed
        elif w&0x0c000000==0x04000000:
            base=w>>16&15;rd=w>>12&15;a=self.reg(base)
            off=w&4095
            if w&0x2000000:
                assert w&0xff0==0,('scaled memory',hex(w))
                off=self.reg(w&15)
            changed=(a+(off if w&0x800000 else -off))&MASK
            addr=changed if w&0x1000000 else a;n=1 if w&0x400000 else 4
            if w&0x100000:
                v=self.m.u(addr,n)
                if rd==15:self.branch(v);nextpc=self.r[15]
                else:self.r[rd]=v
            else:self.m.put(addr,self.reg(rd),n)
            if not w&0x1000000 or w&0x200000:self.r[base]=changed
        elif w&0x0c000000==0:
            op=w>>21&15;a=self.reg(w>>16&15);rd=w>>12&15
            if w&0x2000000:
                b=w&255;rot=((w>>8)&15)*2;b=((b>>rot)|(b<<(32-rot)))&MASK if rot else b
            else:
                b=self.reg(w&15);shift=w>>7&31;typ=w>>5&3
                assert not w&0x10,('register shift',hex(w))
                if typ==0:b=(b<<shift)&MASK
                elif typ==1:b=b>>(shift or 32)
                elif typ==2:b=((b if b<0x80000000 else b-0x100000000)>>(shift or 32))&MASK
                else:assert shift;b=((b>>shift)|(b<<(32-shift)))&MASK
            sf=bool(w&0x100000)
            if op in (2,4,10,11):
                if sf or op>=10:v=self.arithmetic(a,b,op in (2,10))
                else:v=(a-b if op==2 else a+b)&MASK
            elif op==0:v=a&b
            elif op==1:v=a^b
            elif op==8:v=a&b
            elif op==12:v=a|b
            elif op==13:v=b
            elif op==14:v=a&~b&MASK
            elif op==15:v=~b&MASK
            else:raise AssertionError(('data op',op,hex(w)))
            if sf and op not in (2,4,10,11):self.flags(v)
            if op not in (8,9,10,11):
                if rd==15:self.branch(v);nextpc=self.r[15]
                else:self.r[rd]=v
        else:raise AssertionError(('ARM unknown',hex(pc),hex(w)))
        self.r[15]=nextpc&MASK
    def step_thumb(self):
        pc=self.r[15];h=self.m.u(pc,2);nextpc=pc+2
        if h&0xfe00 in (0xb400,0xbc00):
            pop=bool(h&0x800);regs=[i for i in range(8) if h>>i&1]
            if h&0x100:regs.append(15 if pop else 14)
            a=self.r[13] if pop else self.r[13]-4*len(regs)
            for i,n in enumerate(regs):
                if pop:
                    v=self.m.u(a+4*i)
                    if n==15:self.branch(v);nextpc=self.r[15]
                    else:self.r[n]=v
                else:self.m.put(a+4*i,self.r[n])
            self.r[13]=a+4*len(regs) if pop else a
        elif h&0xf800==0x2000:self.r[h>>8&7]=h&255;self.flags(h&255)
        elif h&0xf800 in (0x2800,0x3800):
            n=h>>8&7;v=self.arithmetic(self.r[n],h&255,True)
            if h&0xf800==0x3800:self.r[n]=v
        elif h&0xff00==0x4600:self.r[(h&7)|((h>>4)&8)]=self.reg(h>>3&15)
        elif h&0xf800 in (0x6000,0x7000):
            n=1 if h&0x1000 else 4
            self.m.put(self.r[h>>3&7]+((h>>6&31)*n),self.r[h&7],n)
        elif h&0xf800==0x4800:self.r[h>>8&7]=self.m.u(((pc+4)&~3)+4*(h&255))
        elif h&0xf500==0xb100:
            if (self.r[h&7]!=0)==bool(h&0x800):nextpc=pc+4+((h>>3&31)<<1)+((h>>9&1)<<6)
        elif h&0xf000==0xd000:
            v=h&255;v-=256 if v&128 else 0
            if self.condition(h>>8&15):nextpc=pc+4+v*2
        elif h&0xff80==0x4700:self.branch(self.r[h>>3&15]);nextpc=self.r[15]
        elif h&0xf800==0xf000:
            j=self.m.u(pc+2,2);sign=h>>10&1;i1=1^(j>>13&1)^sign;i2=1^(j>>11&1)^sign
            d=(sign<<24)|(i1<<23)|(i2<<22)|((h&1023)<<12)|((j&2047)<<1)
            if d&0x1000000:d-=0x2000000
            exchange=j&0xd001==0xc000;link=j&0x4000!=0
            if link:self.r[14]=(pc+4)|1
            dest=(((pc+4)&~3) if exchange else pc+4)+d
            if exchange:self.thumb=False
            nextpc=dest
        else:raise AssertionError(('Thumb unknown',hex(pc),hex(h)))
        self.r[15]=nextpc&MASK
