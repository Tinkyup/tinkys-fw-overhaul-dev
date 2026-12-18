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
layouts={menu+0x350:'host'}
bound=[];sounds=[]
def readname():
 return bytes(emu.mem_read(x(1),22)).split(b'\0')[0].decode()
binders=[0x15a45e0,0x15a89f0,0x15bffe0,0x15b9dd0]
def intercept(u,pc,*args):
 if pc==0xff2d0:
  sounds.append(readname())
 elif pc==0x65cd00:
  assert x(1)==ext+0x570
  x(0,val if saved is not None else 0)
 elif pc==0x719980:
  assert x(0)==ext+0x570
  writes.append(x(1))
 elif pc==0x1592960:
  parent=layouts[x(0)];key=readname()
  assert key in {'host':['F0','M0','D0'],'F0':['L_UnitInfo','L_MasteryInfo','L_Status']+['L_Item%02d'%j for j in range(6)],'L_Status':['L_BattleStatus','L_BasicStatus']}[parent]
  ptr=0x2400000+len(layouts)*16
  if key in layouts.values():ptr=next(k for k,j in layouts.items() if j==key)
  layouts[ptr]=key;x(0,ptr)
 elif pc==0x7abde0:
  assert x(0)==0x1ac83df and x(1)<6
  wr(0x2430000,('L_Item%02d'%x(1)).encode()+b'\0');x(0,0x2430000)
 elif pc in [0x15915b0,0x15ac040]:
  slot=int(layouts[x(0)][-2:])
  address=get(menu+0x428)+0x33c+slot*8
  if pc==0x15915b0:assert x(1)==int(bool(get(address,2)))
  else:assert x(1)==address and get(address,2) and x(5)==0x1acbd15 and x(6)==0x1af52b4
 elif pc in binders:
  assert x(1)==get(menu+0x428)
  bound.append(pc)
 elif pc==0x1593c40:
  key=readname()
  parent=layouts[x(0)]
  assert key in ['K0','F0','M0','D0'] if parent=='host' else key[0] in 'AC' or key[0]==parent[0].replace('M','R')
  if parent!='host':key=parent+key
  (visible.add if x(2) else visible.discard)(key)
 else:x(0,1)
 emu.reg_write(UC_ARM64_REG_PC,x(30))
for a in [0xff2d0,0x10c830,0x10cff0,0x65cd00,0x719980,0x1593c40,0x14962a0,0x1592960,0x7abde0,0x15915b0,0x15ac040,*binders]:emu.hook_add(UC_HOOK_CODE,intercept,begin=a,end=a)
def run(a,stop):
 emu.emu_start(a,stop,count=3800)
 assert emu.reg_read(UC_ARM64_REG_PC)==stop,(hex(a),hex(emu.reg_read(UC_ARM64_REG_PC)))
 assert emu.reg_read(UC_ARM64_REG_SP)==0x24f0000
# Use the actual TBNZ instructions for -Y, +Y, -X and +X as our oracle.
def direction(site):
 ins=get(site,4)
 assert ins&0xff00001f==0x37000009
 return 1<<((ins>>19)&31)
UP,DOWN,LEFT,RIGHT=map(direction,[0x735464,0x7354f4,0x735308,0x7353c8])
def use(mask):
 x(19,menu);x(22,pad);put(pad+32+0x3b8,mask,4);run(0x171391c,0x1713f30)
def check(v):
 assert get(scene+0xf3,1)==v and ("K0" in visible)==(not v) and ("D0" in visible)==(v>127),(pid,saved,v,visible)
 if v:
  assert {'F0','M0','M0R'+str(v&15),'M0A'+str((v>>4)&7)}<=visible,visible
  if v>127:assert {'D0D'+str(v&15),'D0A'+str((v>>4)&7)}<=visible
  x(19,person);x(24,ext);run(0x7effa8,0x7effbc)
  assert x(8)==min(v&15,2)
def openpreview():
 bound.clear();x(20,menu);run(0x16eb178,0x16eb17c);assert x(0)==1 and bound==binders,bound
t=SK(root/'out143/04007EF01F8AE000/Mods/romfs/GameData/Person.bin')
for j in range(6):put(unit+0x33c+8*j,j%3,2)
num=0;owners=set()
for pid in list(t.rows):
 if not pid or not pid.startswith('PID_') or not t.get(pid,3)&1:continue
 h=fnv('衣装_'+pid[4:]);put(ext+0x570,h)
 assert h&0xffffff not in owners;owners.add(h&0xffffff)
 choices=[1,3]+[4]*(pid in P3_PIDS)+[5]*(pid in PIDS)+[6,7,8,9]
 for saved in [None,0,2,*choices]:
  put(val+32,saved or 0,1);writes.clear();openpreview()
  first=saved if saved in choices else 1
  base=first if first<6 else 1
  def focus(row):
   assert visible&{'M0C0','M0C1','M0C2'}=={'M0C'+str(row)},visible
  focus(0)
  for ear in [1,2,3,4,0]:use(RIGHT);check(first+16*ear)
  use(LEFT);check(first+64);use(RIGHT)
  use(DOWN);focus(1)
  for row,subset in [(1,[base,6,7,8,9]),(2,[n for n in choices if n<6])]:
   idx=subset.index(first if row==1 else base)
   for step in [-1,1]:
    for j in range(len(subset)):
     use(LEFT if step<0 else RIGHT);idx=(idx+step)%len(subset);check(subset[idx]);focus(row)
   use(DOWN);focus((row+1)%3)
  use(2);check(0);assert not writes
  openpreview();use(1);check(first+128);assert not writes
  use(RIGHT);check(first+128);use(2);check(first);assert not writes
  use(UP);focus(2);use(DOWN);focus(0)
  use(RIGHT);check(first+16)
  use(LEFT);check(first);use(1);use(1);check(0);assert writes==[first]
  num+=1
assert num>=810
assert sounds[-3:]==['SE_SYS_Cursor_Menu','SE_SYS_Decide_M','SE_SYS_Costume_Change'] and 'SE_SYS_Cancel_M' in sounds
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
put(menu,0x2112518);put(menu+0x470,unit);put(menu+0x4f0,1);put(ext+0x570,h)
item=0x2420000
added=[]
def append_stub(u,pc,*args):
 if pc==0x652310:
  assert x(1)==160 and x(2)==16
  x(0,item)
 else:
  assert x(0)==menu and x(1)==item
  put(item+8,menu);added.append(item)
 u.reg_write(UC_ARM64_REG_PC,x(30))
for site in (0x652310,0x1714cc0):emu.hook_add(UC_HOOK_CODE,append_stub,begin=site,end=site)
for source,restricted in [(0,0),(1,1),(1,0)]:
 x(19,menu);x(20,1);run(0x17e2328,0x17e232c)
 assert x(7)==257
 x(23,x(7) if source else 1);x(8,1);run(0x17e6234,0x17e6238)
 put(menu+0x4e1,restricted,1)
 run(0x17e6f3c,0x17e6f40)
 assert len(added)==source*(1-restricted)
assert get(item+0x90)==unit and get(item+0x99,1)==90
assert [get(get(item)+off) for off in (24,200,464)]==[0x17e7930,0x17e7940,0x17e7aa0]
x(0,item)
x(30,0x24e0000);run(0x17e7930,0x24e0000)
assert bytes(emu.mem_read(x(0),20))==b'MID_KeyHelp_Costume\0'
saved=0x29;put(val+32,saved,1);writes.clear()
x(0,item);run(0x17e7954,0x17e7a88)
assert get(menu+0x4f3,1)==saved and 'M0R9' in visible and 'M0A2' in visible
assert 'K0' not in visible
for unrelated in (0x80,0x400,0x1000,0x2000,0x4000):
 x(19,menu);x(22,pad);put(pad+32+0x3b8,unrelated,4)
 run(0x171391c,0x1713f3c)
 focus(0)
 assert get(menu+0x4f3,1)==saved and not writes
for row in (1,2,0):
 use(DOWN<<4);focus(row)
for row in (2,1,0):
 use(UP<<4);focus(row)
use(RIGHT<<4);use(LEFT<<4);use(RIGHT);use(DOWN);use(RIGHT);use(1);use(1)
assert 'K0' in visible
assert writes==[0x31] and get(menu+0x4f3,1)==0
put(item+0x99,0,1);x(0,item);run(0x17e7954,0x17e7958)
print('inventory selection, accessory, save, Arts passthrough passed')

# Model the material callback with a linear test gamma. Check both native
# string representations, skipped materials, and the original continuation.
part,app,mat,ptr,vt=[0x2420000+0x1000*j for j in range(5)]
for addr,value in [(part+240,ptr),(ptr+24,ptr),(ptr+312,ptr+512),
 (ptr+320,ptr+544),(ptr+512,mat+1024),(ptr+528,mat),(mat,vt),
 (vt+64,0x24c0000),(0x216ca70,ptr+96)]:put(addr,value)
wr(ptr+96,struct.pack('<f',1.))
wr(mat+1024+376,b'\x10Mat_Body')
wr(mat+376,b'\x12Mat_Dress')
colors=[]
def glow_stub(u,pc,*args):
 if pc==0x24c0000:
  assert x(0)==mat and x(2)==13 and bytes(u.mem_read(x(1),13))==b'EmissionColor'
  colors.append(struct.unpack('<4f',u.reg_read(UC_ARM64_REG_Q0).to_bytes(16,'little')))
 u.reg_write(UC_ARM64_REG_PC,x(30))
for addr in [0x24c0000,0x1a428b0]:emu.hook_add(UC_HOOK_CODE,glow_stub,begin=addr,end=addr)
for model,rgb,expected in [(b'CD_192a',[30,60,120],(.25,.5,1,1)),
 (b'Character/CD/193g/CD_193g',[100,25,50],(1,.25,.5,1)),
 (b'CD_190a',[255,0,0],None),(b'CD_194a',[0,255,0],None),(b'CD_412',[0,0,255],None)]:
 colors.clear()
 if len(model)>22:
  wr(app+184,struct.pack('<QQQ',33,len(model),app+600));wr(app+600,model)
 else:wr(app+184,bytes([2*len(model)])+model)
 wr(app+56,bytes(rgb))
 x(19,part);x(20,0x1b2b000);x(21,app)
 run(0x10a73e4,0x10a73e8)
 assert x(20)==0x1b2b964 and colors==([] if expected is None else [expected]),(model,colors)
print('Agarthan primary emission and unrelated body controls passed')
