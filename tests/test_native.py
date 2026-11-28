import copy,hashlib,json,struct,subprocess,sys,time,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PACKAGE=ROOT.parent
sys.path.insert(0,str(PACKAGE));sys.path.insert(0,str(ROOT))
from emulate import CPU,Memory
from src.original import Original
from display_model import label,patched_reader
C=json.loads((PACKAGE/'build/contract.json').read_text())
P=Original(PACKAGE/'data/original_excerpt.json')
P89=json.loads((PACKAGE/'data/p89_reference.json').read_text())

def parent_cpu(args=('run',),kernel=None):
    mem=Memory();mem.write(0x10000,(PACKAGE/'build/ff_rew_plus').read_bytes())
    addr=0x70001000;argv=[]
    for word in ('ff_rew_plus',)+args:
        argv.append(addr);mem.write(addr,word.encode()+b'\0');addr+=128
    stack=0x70000000;mem.put(stack,len(argv))
    for i,a in enumerate(argv):mem.put(stack+4+4*i,a)
    mem.put(stack+4+4*len(argv),0);mem.put(stack+8+4*len(argv),0)
    cpu=CPU(mem,C['symbols']['_start'],kernel);cpu.r[13]=stack
    return cpu

class Kernel:
    def __init__(self,*,bad_guard=None,fail_poke=None,bad_readback=None,fail_rollback=False,deny_options=False,fork_result=3456):
        self.child=Memory(P);self.output='';self.calls=[];self.pokes=0;self.waits=0;self.detached=False;self.killed=False;self.execed=False
        self.fail_poke=fail_poke;self.bad_readback=bad_readback;self.fail_rollback=fail_rollback;self.failed=False
        self.deny_options=deny_options;self.fork_result=fork_result;self.write_addresses=[];self.fdpos={};self.fdnames={};self.dir_sent=False
        if bad_guard is not None:
            a,old,new=C['word_records'][bad_guard];self.child.put(a,old^0x80)
        self.ready_phase='original'
    def __call__(self,cpu):
        r=cpu.r;n=r[7];self.calls.append(n);result=0
        if n==1:cpu.done=True;cpu.exit=r[0];return
        if n==2:result=self.fork_result
        elif n==126:pass
        elif n==114:
            self.waits+=1;cpu.m.put(r[1],0x057f if self.waits==1 and not self.killed else 0)
            result=3456
        elif n==26:
            req,pid,a,data=r[:4]
            if req==0:pass
            elif req==0x4200:result=-22 if self.deny_options else 0
            elif req==2:cpu.m.write(data,self.child.read(a,4))
            elif req==4:
                assert not self.detached and not self.killed
                self.pokes+=1
                if self.pokes==self.fail_poke or self.failed and self.fail_rollback:result=-5;self.failed=True
                else:
                    self.child.put(a,data);self.write_addresses.append(a)
                    if self.pokes==self.bad_readback:self.child.put(a,data^1);self.failed=True
            elif req==17:
                self.detached=True
                states=[self.child.u(a)==new for a,old,new in C['word_records'] if old!=new]
                assert all(states) or not any(states),'partial patch exposed at detach'
            else:raise AssertionError(('ptrace request',req))
        elif n==37:self.killed=True
        elif n==11:
            assert cpu.m.string(r[0])=='/usr/local/bin/bdpprog.1'
            self.execed=True;cpu.done=True;cpu.exit='exec';return
        elif n==4:
            assert r[0]==1
            self.output+=cpu.m.read(r[1],r[2]).decode();result=r[2]
        elif n==5:
            path=cpu.m.string(r[0]);assert r[1]==0,('status opened writable',path)
            fd=len(self.fdnames)+8;self.fdnames[fd]=path;self.fdpos[fd]=0;result=fd
        elif n==6:pass
        elif n==217:
            assert self.fdnames[r[0]]=='/proc'
            if not self.dir_sent:
                raw=b''
                for name in ('self','8912','8913','8914'):
                    part=struct.pack('<QQHB',123,0,32,8)+name.encode()+b'\0'
                    raw+=part.ljust(32,b'\0')
                cpu.m.write(r[1],raw);result=len(raw);self.dir_sent=True
        elif n==85:
            path=cpu.m.string(r[0]);data=('/usr/local/bin/bdpprog.1' if path=='/proc/8913/exe' else '/bin/bash').encode()
            cpu.m.write(r[1],data);result=len(data)
        elif n==19:
            assert self.fdnames[r[0]]=='/proc/8913/mem';self.fdpos[r[0]]=r[1];result=r[1]
        elif n==3:
            assert self.fdnames[r[0]]=='/proc/8913/mem'
            data=self.child.read(self.fdpos[r[0]],r[2]);cpu.m.write(r[1],data);result=len(data)
        else:raise AssertionError(('syscall',n,tuple(r[:6])))
        r[0]=result&0xffffffff
    def patched(self):
        for a,old,new in C['word_records']:self.child.put(a,new)
    def profiles(self,values=(7,8,11,15,16)):
        for i in range(6):
            for side,off in enumerate((12,20)):
                ptr=0x50000000+i*64+side*24
                self.child.put(0x1284280+i*32+off,ptr)
                self.child.put(0x1284280+i*32+off+4,5,1)
                self.child.write(ptr,struct.pack('<5I',*values))

class NativeTests(unittest.TestCase):
    def test_01_real_launcher_commits_before_detach(self):
        k=Kernel();c=parent_cpu(kernel=k);self.assertEqual(c.run(),0)
        self.assertTrue(k.detached);self.assertFalse(k.killed);self.assertIn('BEFORE_FIRST_PLAYER_INSTRUCTION=YES',k.output)
        self.assertEqual(set(k.write_addresses),{a for a,o,n in C['word_records'] if o!=n})
        for a,o,n in C['word_records']:self.assertEqual(k.child.u(a),n)
    def test_02_each_guard_rejects_without_writes(self):
        for index in range(len(C['word_records'])):
            k=Kernel(bad_guard=index);c=parent_cpu(kernel=k);self.assertEqual(c.run(),0)
            self.assertEqual(k.pokes,0,index);self.assertTrue(k.detached,index);self.assertIn('GUARD_REJECTED',k.output)
    def test_03_each_failed_write_rolls_back_before_detach(self):
        writes=sum(o!=n for a,o,n in C['word_records'])
        for fail in range(1,writes+1):
            k=Kernel(fail_poke=fail);c=parent_cpu(kernel=k);self.assertEqual(c.run(),0)
            self.assertTrue(k.detached,fail);self.assertFalse(k.killed,fail)
            for a,o,n in C['word_records']:self.assertEqual(k.child.u(a),o,(fail,hex(a)))
    def test_04_corrupt_readback_never_resumes_partial(self):
        k=Kernel(bad_readback=3);c=parent_cpu(kernel=k);self.assertEqual(c.run(),'exec')
        self.assertTrue(k.killed and k.execed);self.assertFalse(k.detached)
    def test_05_rollback_failure_restarts_clean(self):
        k=Kernel(fail_poke=3,fail_rollback=True);c=parent_cpu(kernel=k);self.assertEqual(c.run(),'exec')
        self.assertTrue(k.killed and k.execed);self.assertFalse(k.detached)
    def test_06_denied_options_and_fork_fallback(self):
        k=Kernel(deny_options=True);c=parent_cpu(kernel=k);self.assertEqual(c.run(),0);self.assertEqual(k.pokes,0)
        for fork in (0,-12):
            k=Kernel(fork_result=fork);c=parent_cpu(kernel=k);self.assertEqual(c.run(),'exec');self.assertTrue(k.execed)
    def test_07_status_reads_only_and_distinguishes_initialization(self):
        for phase in ('original','code','wrong_profile','active'):
            k=Kernel()
            if phase!='original':k.patched()
            if phase=='wrong_profile':k.profiles((3,5,6,7,8))
            elif phase=='active':k.profiles()
            c=parent_cpu(('status',),kernel=k);self.assertEqual(c.run(),0)
            want='STATE=INACTIVE' if phase=='original' else 'STATE=ACTIVE' if phase=='active' else 'STATE=INITIALIZING'
            self.assertIn(want,k.output,(phase,k.output));self.assertNotIn(26,k.calls);self.assertEqual(k.pokes,0)
    def test_08_display_all_languages(self):
        contract=copy.deepcopy(P89);contract['patches']=C['patches']
        read=patched_reader(P.read,contract)
        for route in P89['display_routes']:
            for lang in range(12):
                for expected,code in enumerate((7,8,11,15,16),1):
                    self.assertEqual(label(read,contract,route,code,lang,remap={}),expected,(route,lang,code))
    def test_09_allocators_and_copy_routines(self):
        for entry in (0x14e990,0x14e9be):
            for alloc in (0,0x50000000):
                m=Memory(P)
                for patch in C['patches']:m.write(patch['address'],bytes.fromhex(patch['patched']))
                c=CPU(m,entry);c.thumb=True;c.r=[0x76543210+i for i in range(16)];c.r[15]=entry
                c.r[0]=0x60000000;c.r[1]=0x60000020;c.r[13]=0x70010000;c.r[14]=0x10000000
                saved=c.r[3:6];sp=c.r[13]
                def malloc(cpu):
                    self.assertEqual(cpu.r[0],20)
                    cpu.r[0]=alloc;cpu.r[1]=0xdddddddd;cpu.r[2]=0xeeeeeeee;cpu.r[3]=0xffffffff
                    cpu.branch(cpu.r[14])
                c.external[0x780d78]=malloc
                c.run(stop=0x10000000)
                self.assertEqual(c.r[0],0 if alloc else 0xfffffffd)
                self.assertEqual(c.r[3:6],saved);self.assertEqual(c.r[13],sp)
                self.assertEqual(m.u(0x60000020,1),5);self.assertEqual(m.u(0x60000000),alloc)
                if alloc:self.assertEqual(m.read(alloc,20),struct.pack('<5I',7,8,11,15,16))
        for size in (0,4,16,20,24,64):
            m=Memory(P)
            for patch in C['patches']:m.write(patch['address'],bytes.fromhex(patch['patched']))
            m.write(0x50000100,bytes(range(64)));m.write(0x50000000,b'\xaa'*80)
            c=CPU(m,0x14e994);c.thumb=True;c.r[0]=0x50000000;c.r[1]=0x50000100;c.r[2]=size;c.r[13]=0x70010000;c.r[14]=0x10000000
            def memcpy(cpu):
                cpu.m.write(cpu.r[0],cpu.m.read(cpu.r[1],cpu.r[2]));cpu.branch(cpu.r[14])
            c.external[0x77b9d8]=memcpy;c.run(stop=0x10000000)
            expected=struct.pack('<5I',7,8,11,15,16) if size==20 else bytes(range(size))
            self.assertEqual(m.read(0x50000000,size),expected)
            self.assertEqual(m.read(0x50000000+size,80-size),b'\xaa'*(80-size))
    def test_10_original_rate_records_and_gui_data_untouched(self):
        read=patched_reader(P.read,{'patches':C['patches']})
        for row in P89['rate_guards']:
            raw=bytes.fromhex(row['original']);self.assertEqual(read(row['address'],len(raw)),raw)
        for row in C['patches']:self.assertLess(row['address'],0x11d8000)
    def test_11_relocations_and_known_mod_addresses_do_not_overlap(self):
        # Address map from previously reviewed companion patches (RU layout).
        mods=[(0x306f8,12),(0x3294c,12),(0x2aefc0,16),(0xa1fb62,20),
              (0x1c006c8,12),(0x1c007e4,12),(0x11d8e40,4),(0x1c03a00,0x300),
              (0x1c11200,0x300),(0x1281638,4),(0x1238c20,120),(0x4cbfdc,4),
              (0x8da2a4,2),(0x8483bc,4),(0x84838a,2),(0x8483cc,4),(0x8483e2,2),(0x8486a4,4)]
        for a,old,new in C['word_records']:
            self.assertFalse(any(a<b+n and b<a+4 for b,n in mods))
    def test_12_overlay_migration_is_narrow_and_no_autostart_file_is_bundled(self):
        from tools.migration import patch_init
        from tools.build_example import package_example
        import tempfile,zipfile
        old='#!/bin/bash\nlog(){ :; }\nlaunch_bdp () {\n\tlog "launching original player prog"\n\tsh -c /usr/local/bin/bdpprog.1\n\texit\n}\n# unrelated user content\n'
        changed=patch_init(old)
        self.assertTrue(changed.endswith('# unrelated user content\n'))
        self.assertEqual(patch_init(changed),changed)
        start=changed.index('launch_bdp () {')
        function=changed[start:changed.index('\n}\n',start)+3]
        function=function.replace('log "launching original player prog"',':')
        function=function.replace('[ -x /mnt/ubi_boot/ff_rew_plus/ff_rew_plus ]','[ 1 = 1 ]')
        function=function.replace('sh -c /usr/local/bin/bdpprog.1',"sh -c 'exit 23'")
        for result,expected in ((0,0),(17,17),(126,23),(127,23)):
            run=function.replace('/mnt/ubi_boot/ff_rew_plus/ff_rew_plus run',f"sh -c 'exit {result}'")
            self.assertEqual(subprocess.run(['bash','-c',run+'\nlaunch_bdp'],capture_output=True).returncode,expected)
        for bad in ('',old+old):
            with self.assertRaises(ValueError):patch_init(bad)
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)/'example.zip'
            package_example(PACKAGE/'build/ff_rew_plus',old,target)
            with zipfile.ZipFile(target) as z:
                self.assertEqual(sorted(z.namelist()),['ff_rew_plus/ff_rew_plus','jb_overlay/etc/init.sh'])
                self.assertNotIn('autostart.sh',' '.join(z.namelist()))

if __name__=='__main__':unittest.main(verbosity=2)
