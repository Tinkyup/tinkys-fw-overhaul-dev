"""Dungeon patrols (patrols.py, p1rec/dungeon_patrols_data.py) from the built stage: both routines of the game that walk a
symbol's enemies run on every 遭遇敵 list of the staged HubDispos/Dng_*.bin, Original Difficulty off and on.

Real code: the two loops 0xdc3cd8 and 0xdc27cc with the stub, the Original Difficulty switch. Mocked: the name hash (it records
the name and finds nobody, so the loop goes to the next), the variable lookup.
argv: nothing on the development PC; elsewhere CODE_SEGMENT MODS_IPS HUBDISPOS_FOLDER."""
import sys,struct,re,zlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
if len(sys.argv)==4:segment,ips,folder=map(Path,sys.argv[1:])
else:
    from common import work
    stage=work/(work/'latest.txt').read_text().strip()
    segment,ips,folder=root/'deliver195/patch12/seg10',stage/'Candidates/Mods.ips.disabled',stage/'Mods/romfs/GameData/HubDispos'
sys.path[:0]=[str(root/p) for p in ('native12','p1rec','','gd','deliver195/arm-test/root/usr/lib/python3/dist-packages')]
import numpy as np
from unicorn import *
from unicorn.arm64_const import *
import patrols as S,dungeon_patrols_data as D
from isfile import IsFile
from dump import cell
seg=segment.read_bytes();S.check(seg)
blob=ips.read_bytes();patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=int.from_bytes(blob[k+6:k+10],'little')
assert S.SITES.keys()<=patch.keys()
def fnv(t):
    h=0xcbf29ce484222325
    for c in t.encode():h=h*0x100000001b3&0xffffffffffffffff^c
    return h
KEY=fnv('因果報酬_レベル_6章以降')
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x400000)
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=w
image[image==0xd65f0fff]=0xd65f03c0;image[image==0xd503237f]=0xd503201f
u.mem_write(0,image.tobytes())
Q=lambda a,*v:u.mem_write(a,struct.pack(f'<{len(v)}Q',*v))
reg=lambda i:UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i
get=lambda i:u.reg_read(reg(i))
STATE,VAR,SYMBOLS,LIST,TEXT,SP=0x3000000,0x3010000,0x3020000,0x3030000,0x3040000,0x33f0000
Q(0x224ab10,STATE);Q(STATE+0x30,STATE+0x900)
original=False;seen=[];asked=0
def back(v):
    for i in range(1,18):u.reg_write(reg(i),0xdead0000+i)
    u.reg_write(reg(0),v);u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
def hook(u,pc,size,_):
    global asked
    if pc==0x7acc80:
        a=get(0);seen.append(bytes(u.mem_read(a,200)).split(b'\0')[0].decode());back(0)
    else:
        asked+=1;key,=struct.unpack('<Q',u.mem_read(get(1),8));hit=original and key==KEY
        if hit:u.mem_write(VAR+0x20,struct.pack('<I',1))
        back(VAR if hit else 0)
for p in (0x7acc80,0x65cd00):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
# where a symbol's turn starts, where the next one's would, base and index of the symbol array
WALKS=((0xdc3cd8,0xdc3ec4,19,23),(0xdc27cc,0xdc27c0,28,25))
def walk(names,on):
    """what each routine reads for a symbol with this list (names of up to 22 bytes stand in the string itself, like in the game)"""
    global original
    original=on;text=TEXT;Q(SYMBOLS+0x100+0x2d0,LIST,LIST+0x18*len(names));Q(SYMBOLS+8*2,SYMBOLS+0x100)
    for i,n in enumerate(names):
        b=n.encode()+b'\0'
        if len(b)<=23:u.mem_write(LIST+0x18*i,bytes([2*len(b)-2])+b)
        else:Q(LIST+0x18*i,1,len(b)-1,text);u.mem_write(text,b);text+=len(b)+15&~15
    out=[]
    for start,end,base,index in WALKS:
        for i in range(30):u.reg_write(reg(i),0x5555*(i+1))
        u.reg_write(reg(base),SYMBOLS);u.reg_write(reg(index),2);u.reg_write(UC_ARM64_REG_SP,SP);seen.clear()
        free={21,22} if start==0xdc3cd8 else {24,20};keep={i:get(i) for i in range(19,30) if i not in free}
        u.emu_start(start,end,count=100000)
        assert u.reg_read(UC_ARM64_REG_PC)==end and u.reg_read(UC_ARM64_REG_SP)==SP and all(get(i)==v for i,v in keep.items())
        out.append(list(seen))
    assert out[0]==out[1],out
    return out[0]
cases=changed=five=0
for p in sorted(folder.glob('Dng_*.bin')):
    K=IsFile(p.read_bytes())
    for l,o,F in D.rows(K):
        L=cell(K,o,F['遭遇敵']);patrol=D.patrol(l,cell(K,o,F['シンボル']))
        if len(L)>D.SIZE:want={False:L[:D.SIZE],True:L[D.SIZE:]};changed+=1
        else:want={False:L,True:L}
        assert not patrol or len(want[False])==D.SIZE,(p.name,L)
        five+=patrol
        for on in want:
            assert walk(L,on)==want[on],(p.name,L,on);cases+=2
# lengths around the limit; a short list never asks the switch
for n in range(0,12):
    L=['DN_%d'%i for i in range(n)];asked=0
    assert walk(L,False)==L[:5] and walk(L,True)==(L[5:] or L);assert n>5 or not asked;cases+=4
assert changed
print('Dungeon patrols:',cases,'cases passed,',changed,'changed lists,',five,'patrols, all of five')
