"""The recruit switches in the random free-roam placement (recruit_gate.py): the real code from SITE on, with the older gate behind it,
for Lind, Nomved, Gladius and Shenlo, on and not on the player's side, for every value of the switches, the festival flag and the Part.

Mocked: the name hash (computed here), the army lookup, the variable lookup, the game's own placement check.
argv: nothing on the development PC (the built stage); elsewhere CODE_SEGMENT MODS_IPS [new], where new adds recruit_gate.py's words to
an IPS that does not have them yet."""
import sys,struct,itertools
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if len(sys.argv)>2:segment,ips=(Path(a).resolve() for a in sys.argv[1:3])
else:
    from common import work
    segment,ips=root/'deliver195/patch12/seg10',work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled'
sys.path[:0]=[str(root/p) for p in ('native12','p1rec','','gd','exefs','deliver195/arm-test/root/usr/lib/python3/dist-packages')]
import numpy as np
from unicorn import *
from unicorn.arm64_const import *
import recruit_gate as S
seg=segment.read_bytes();S.check(seg);blob=ips.read_bytes();patch={};p=5
while blob[p:p+4]!=b'EEOF':
    a,n=struct.unpack_from('>IH',blob,p);p+=6
    for k in range(0,n,4):patch[a-256+k]=int.from_bytes(blob[p+k:p+k+4],'little')
    p+=n
gate=S.target(patch[S.SITE],S.SITE)
if 'new' in sys.argv:
    import os;here=os.getcwd();os.chdir(root/'exefs')
    import gapasm
    os.chdir(here)
    gapasm.mem=seg+bytes(-len(seg)%4096);words,_=S.build(gapasm,patch,set(patch));patch.update(words);print(len(words),'words added')
stub=S.target(patch[gate],gate);assert S.ins(patch[stub],stub)==S.FIRST
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=w
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x100000);u.mem_write(0,image.tobytes())
Q=lambda a,*v:u.mem_write(a,struct.pack(f'<{len(v)}Q',*v))
X=lambda i:UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_LR if i==30 else UC_ARM64_REG_X0+i
GAME,VARS,PERSON,TEXT,SP=0x3000000,0x3010000,0x3020000,0x3021000,0x30f0000
Q(S.GAME,GAME);Q(GAME+0x30,GAME+0x900);Q(PERSON+8,TEXT)
state={}
def back(v):
    for i in range(1,18):u.reg_write(X(i),0xdead0000+i)
    u.reg_write(X(0),v);u.reg_write(UC_ARM64_REG_PC,u.reg_read(X(30)))
def hook(u,pc,size,_):
    a=[u.reg_read(X(i)) for i in range(5)]
    if pc==S.HASH:back(S.fnv(bytes(u.mem_read(a[0],80)).split(b'\0')[0].decode()))
    elif pc==S.ARMY:
        assert u.mem_read(a[1],4)==b'\xf1\0\0\0' and struct.unpack('<Q',u.mem_read(a[0],8))[0]==PERSON;back(state['army'])
    elif pc==S.VARIABLE:
        v=state['vars'].get(struct.unpack('<Q',u.mem_read(a[1],8))[0]);slot=VARS+0x40*(1+len(state['asked']));state['asked'].append(v)
        if v is not None:u.mem_write(slot+0x20,struct.pack('<I',v))
        back(slot if v is not None else 0)
    elif pc==0xfbb3c0:state['native']=a;back(1)
for p in (S.HASH,S.ARMY,S.VARIABLE,0xfbb3c0):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
# The older gate first writes the New Game+ flag (its own routine, unchanged): skipped here.
writer=S.target(patch[gate+20],gate+20);u.hook_add(UC_HOOK_CODE,lambda u,*_:back(1),begin=writer,end=writer)
def run(pid,army,values,part):
    state.update(army=0x7777 if army else 0,vars={S.fnv(k):v for k,v in values.items()},asked=[],native=None)
    u.mem_write(TEXT,pid.encode()+b'\0');u.mem_write(GAME+0x3c,struct.pack('<I',part))
    args=[0x5000,PERSON,0x5002,0x5003,0x5004]
    for i in range(31):u.reg_write(X(i),args[i] if i<5 else 0x4000+i)
    u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(S.SITE,S.SITE+4,count=5000)
    assert u.reg_read(UC_ARM64_REG_PC)==S.SITE+4 and u.reg_read(UC_ARM64_REG_SP)==SP and all(u.reg_read(X(i))==0x4000+i for i in range(19,30))
    assert state['native'] in (None,args),state['native']
    assert bool(state['native'])==bool(u.reg_read(X(0))&1)
    return u.reg_read(X(0))&1
OLD={'PID_グラディウス':None,'PID_シンラ':'因果報酬_状態_7章'}
count=0
for pid in [*S.PEOPLE,*OLD]:
    switch,flag=S.PEOPLE.get(pid,(OLD.get(pid),S.FEST))
    for army,off,fest,part,ng in itertools.product((0,1),(None,0,1),(None,0,1),(1,2,3),(0,1)):
        values={k:v for k,v in ((switch,off),(S.FEST,fest)) if k and v is not None};got=run(pid,army,values,part);count+=1
        if pid=='PID_FW_リンド':want=part==3 and (army or not off)       # Part 3 only, as before
        elif pid=='PID_グラディウス':want=1             # not in the older gate, unchanged
        else:want=army or (not off and fest==1)
        assert got==bool(want),(pid,army,off,fest,part,got)
    print(pid,'right')
print(count,'cases, stub at',hex(stub),'OK')
