"""Run the level test of the level-up screen (levelup_quote.py) from the built Mods IPS for every level, with the boon on, off
and never bought. Real code: the site, its stub and CAP. Mocked: only the variable lookup 0x65cd00."""
from common import *
import numpy as np,levelup_quote as Q
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
from outfits import fnv
with (work/'extra-words.csv').open(encoding='utf-8-sig') as f:sites=[int(r['Address'],16) for r in csv.DictReader(f) if r['Purpose']==Q.PURPOSE]
seg=(root/'deliver195/patch12/seg10').read_bytes()
blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=blob[k+6:k+10]
site,=[a for a in sites if (int.from_bytes(seg[a:a+4],'little')&0xfffffc1f)==0x7101881f]
reg=int.from_bytes(seg[site:site+4],'little')>>5&31
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x100000)
u.mem_write(0,seg[:len(seg)//4*4])
for p,w in patch.items():u.mem_write(p,w)
STATE,VARS,SP=0x3000000,0x3004000,0x30f0000
LV,ON=fnv('因果報酬_レベル_2章以降'),fnv('因果報酬_状態_2章以降')
now={};seen=[]
X=lambda i:UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X30 if i==30 else UC_ARM64_REG_X0+i
def lookup(u,*_):
    key=struct.unpack('<Q',u.mem_read(u.reg_read(X(1)),8))[0];seen.append(key)
    v=now.get(key)
    if v is not None:u.mem_write(VARS+0x20,struct.pack('<I',v))
    for i in range(1,18):u.reg_write(X(i),0xdead0000+i)
    u.reg_write(X(0),0 if v is None else VARS)
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(X(30)))
u.hook_add(UC_HOOK_CODE,lookup,begin=0x65cd00,end=0x65cd00)
u.mem_write(0x224ab10,struct.pack('<Q',STATE));u.mem_write(STATE+0x30,struct.pack('<Q',STATE+0x900))
hi=site+8;take=site+4+4*(((int.from_bytes(seg[site+4:site+8],'little')>>5&0x7ffff)^0x40000)-0x40000)
def great(level):
    want={i:0x1111*(i+1) for i in range(31)};want[reg]=level
    for i,v in want.items():u.reg_write(X(i),v)
    u.reg_write(UC_ARM64_REG_SP,SP)
    ends=[]
    h=u.hook_add(UC_HOOK_CODE,lambda u,pc,*_:(ends.append(pc),u.emu_stop()) if pc in (hi,take) else None)
    u.emu_start(site,0,count=5000);u.hook_del(h)
    assert len(ends)==1 and u.reg_read(UC_ARM64_REG_SP)==SP
    assert all(u.reg_read(X(i))==v for i,v in want.items()),[i for i,v in want.items() if u.reg_read(X(i))!=v]
    return ends[0]==take
cases=0
for state,cap in (({},99),({LV:0},99),({LV:1},255),({LV:1,ON:0},255),({LV:1,ON:1},99)):
    now.clear();now.update(state)
    for level in range(1,256):
        assert great(level)==(level>=cap),(state,level)
        cases+=1
assert {LV,ON}<=set(seen)
print('Level-up quotes:',cases,'cases, great line only at the level cap; registers and stack kept')
