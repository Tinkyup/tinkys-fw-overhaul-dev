"""ARM64 selector tests. Use the existing local Unicorn dev install."""
from pathlib import Path
import sys,struct,json
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/x)for x in ('deliver195/arm-test/root/usr/lib/python3/dist-packages','p1rec','work72','')]
from unicorn import *
from unicorn.arm64_const import *
from outfit_alt_data import PIDS,P3_PIDS
from fwsw import fnv
from sk import SK
D=root/'deliver195/preview12'
emu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
emu.mem_map(0,0x2500000)
wr=emu.mem_write
def put(a,v,n=8):wr(a,v.to_bytes(n,'little'))
def get(a,n=8):return int.from_bytes(emu.mem_read(a,n),'little')
def x(n,v=None):
 r=getattr(sys.modules['unicorn.arm64_const'],'UC_ARM64_REG_X'+str(n))
 if v is not None:emu.reg_write(r,v)
 return emu.reg_read(r)
wr(0,(root/'exefs/main.mem').read_bytes())
raw=next((D/'Mods/exefs').glob('*.ips')).read_bytes();i=5
while raw[i:i+4]!=b'EEOF':
 a,z=struct.unpack_from('>IH',raw,i);i+=6
 wr(a-256,raw[i:i+z]);i+=z
scene,menu,group,vec,unit,person,ext,pad,store,val=[0x2300000+i*0x2000 for i in range(10)]
emu.reg_write(UC_ARM64_REG_SP,0x24f0000)
for a,v in [(0x2289410,scene),(menu,0x20c98a8),(0x2234120,group),(group+48,vec),(group+56,vec+8),(vec,unit),(unit+0x188,person),(person+24,ext),(menu+0x428,unit),(pad,pad+32),(0x220ab10,store),(store+48,store+80),(0x2273900,0)]:put(a,v)
visible=set();writes=[]
def intercept(u,pc,*args):
 if pc==0x65cd00:
  assert x(1)==ext+0x570
  x(0,val if saved is not None else 0)
 elif pc==0x719980:
  assert x(0)==ext+0x570
  writes.append(x(1))
 elif pc==0x1593c40:
  assert x(0)==menu+0x350
  key=bytes(emu.mem_read(x(1),3))
  assert key in [b'F1\0',b'F3\0',b'F4\0',b'F5\0']
  (visible.add if x(2) else visible.discard)(key[1]-48)
 else:x(0,1)
 emu.reg_write(UC_ARM64_REG_PC,x(30))
for a in [0x65cd00,0x719980,0x1593c40,0x14962a0]:emu.hook_add(UC_HOOK_CODE,intercept,begin=a,end=a)
def run(a,stop):
 emu.emu_start(a,stop,count=1600)
 assert emu.reg_read(UC_ARM64_REG_PC)==stop,(hex(a),hex(emu.reg_read(UC_ARM64_REG_PC)))
 assert emu.reg_read(UC_ARM64_REG_SP)==0x24f0000
def use(mask):
 x(19,menu);x(22,pad);put(pad+32+0x3b8,mask,4);run(0x171391c,0x1713f30)
def check(v):
 assert get(scene+0xf3,1)==v and visible==({v} if v else set()),(pid,saved,v,visible)
 if v:
  x(19,person);x(24,ext);run(0x7effa8,0x7effbc)
  assert x(8)==min(v,2)
def openpreview():
 x(20,menu);run(0x16eb178,0x16eb17c);assert x(0)==1
t=SK(root/'out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
num=0
for pid in list(t.rows):
 if not pid or not pid.startswith('PID_') or not t.get(pid,3)&1:continue
 h=fnv('衣装_'+pid[4:]);put(ext+0x570,h)
 choices=[1,3]+[4]*(pid in P3_PIDS)+[5]*(pid in PIDS)
 for saved in [None,0,1,2,3,4,5]:
  put(val+32,saved or 0,1);writes.clear();openpreview()
  first={1:3,3:4 if pid in P3_PIDS else 5 if pid in PIDS else 1,4:5 if pid in PIDS else 1}.get(saved,1)
  check(first);idx=choices.index(first)
  for step in [-1,1]:
   for j in range(len(choices)):
    use(4096 if step<0 else 16384);idx=(idx+step)%len(choices);check(choices[idx])
  use(2);check(0);assert not writes
  openpreview();use(1);check(0);assert writes==[first]
  num+=1
assert num==630
clone=0x2316000
put(menu+0x428,clone);put(clone+0x188,person)
writes.clear();openpreview();check(first);put(clone+0x188,person+8)
use(1);check(0);assert not writes
put(menu+0x428,unit)
x(19,menu);x(22,pad);run(0x171391c,0x1713920)
openpreview();put(0x2273900,1);x(19,person);run(0x7effa8,0x7effac);put(0x2273900,0)
put(menu,0x2000000);run(0x171391c,0x1713920);put(menu,0x20c98a8)
put(ext+0x570,h^5);writes.clear();use(1);check(0);assert not writes
print(num,'preview cycles, reverse/forward, apply/cancel, event and stale-person tests passed')
