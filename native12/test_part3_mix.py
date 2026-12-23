"""Part 3 groups (part3_mix.py, p1rec/part3_mix_data.py) from the built stage: the game's own list routine 0xaf89a0 and
its battle type test 0x88ae00 run on every スポット row of the staged Gmap.bin, Original Difficulty off and on.

Real code: 0xaf89a0 with the stub, the Original Difficulty switch, 0x88ae00. Mocked: the name hash, the callback that collects
the forces, the variable lookup, the two calls that find the groups in the battle."""
from common import *
import numpy as np,part3_mix as S
sys.path[:0]=[str(root/'p1rec'),str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages')]
from unicorn import *
from unicorn.arm64_const import *
from outfits import fnv
import part3_mix_data as D
stage=work/(work/'latest.txt').read_text().strip()
seg=(root/'deliver195/patch12/seg10').read_bytes();S.check(seg)
blob=(stage/'Candidates/Mods.ips.disabled').read_bytes();patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=blob[k+6:k+10]
assert S.SITE in patch
T=D.Table((stage/'Mods/romfs/GameData/Gmap.bin').read_bytes());V=D.Table((root/'gd/x/GameData/Gmap.bin').read_bytes())
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x400000)
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=int.from_bytes(w,'little')
image[image==0xd65f0fff]=0xd65f03c0;image[image==0xd503237f]=0xd503201f
u.mem_write(0,image.tobytes())
Q=lambda a,*v:u.mem_write(a,struct.pack(f'<{len(v)}Q',*v))
X=lambda i:u.reg_read(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i)
put=lambda i,v:u.reg_write(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i,v)
def back(v):put(0,v);u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
STATE,VAR,SPOT,LIST,NAMES,CB,MAP,GROUP,ROWS=(0x3000000+0x20000*i for i in range(9));SP=0x33f0000;END=0x33f8000
forces=list(T.rows('勢力'));place={f:ROWS+0x40*i for i,f in enumerate(forces)};names={}
# the resolved 勢力 lookup [0x21b07c0]: one bucket per force, node = next, hash, name, row
Q(0x21b07c0,MAP);now={};got=[];TROOPS=[]
def hook(u,pc,size,_):
    if pc==0x7acc80:back(names[X(0)])
    elif pc==0x65cd00:
        v=now['vars'].get(struct.unpack('<Q',u.mem_read(X(1),8))[0])
        if v is not None:u.mem_write(VAR+0x20,struct.pack('<I',v))
        back(0 if v is None else VAR)
    elif pc==END-0x100:got.append(struct.unpack('<Q',u.mem_read(X(1),8))[0]);back(0)
    elif pc==0x137d3e0:back(SPOT)
    elif pc==0x137c6e0:Q(u.reg_read(UC_ARM64_REG_X8),GROUP,GROUP+8*len(TROOPS),GROUP+8*len(TROOPS));[Q(GROUP+8*i,t) for i,t in enumerate(TROOPS)];back(0)
    elif pc==0x1a730b0:back(0)
for p in (0x7acc80,0x65cd00,END-0x100,0x137d3e0,0x137c6e0,0x1a730b0):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
u.mem_write(0x224ab10,struct.pack('<Q',STATE));Q(STATE+0x30,STATE+0x900)
def start(part,original):
    u.mem_write(STATE+0x3c,struct.pack('<I',part));now['vars']={fnv('因果報酬_レベル_6章以降'):1} if original else {}
def listed(o,L,count,part=3,original=False):
    start(part,original);row=bytearray(T.K.data[o:o+264]);struct.pack_into('<Q',row,0xe8,LIST);row[0xd0:0xd2]=b'\0\0';u.mem_write(SPOT,bytes(row))
    names.clear()
    for i,f in enumerate(L):Q(LIST+8*i,NAMES+8*i);names[NAMES+8*i]=i+1
    # hash i+1 in bucket (i+1)&15
    Q(MAP,MAP+0x100);Q(MAP+0x100+0x58,MAP+0x200,16,0,len(L)+1);u.mem_write(MAP+0x200,bytes(0x80))
    for i,f in enumerate(L):
        node=MAP+0x1000+0x40*i;Q(node,0,i+1,i+1,place[f]);Q(MAP+0x800+0x10*i,node);Q(MAP+0x200+8*(i+1),MAP+0x800+0x10*i)
    Q(CB,CB+0x40);Q(CB+0x40+0x30,END-0x100);Q(CB+0x100+0x20,CB)
    for i in range(30):put(i,0x5555*(i+1))
    keep=[X(i) for i in range(19,30)];put(0,SPOT);put(1,part);put(2,CB+0x100)
    u.reg_write(UC_ARM64_REG_SP,SP);u.reg_write(UC_ARM64_REG_LR,END);got.clear();u.emu_start(S.EXPECT and 0xaf89a0,END,count=200000)
    assert u.reg_read(UC_ARM64_REG_PC)==END and u.reg_read(UC_ARM64_REG_SP)==SP and [X(i) for i in range(19,30)]==keep
    return list(got)
F=T.rows('勢力');flag={f:T.get('勢力',o,'強制BMAP') for f,o in F.items()}
def full(group,part=3):
    """does 0x88ae00 leave the script on the full map path"""
    start(part,False);TROOPS[:]=[]
    for i,f in enumerate(group):
        r=ROWS+0x8000+0x400*i;t=r+0x100;u.mem_write(r,bytes(T.K.data[F[f]:F[f]+200]));u.mem_write(t,bytes(0x240));Q(t+0x60,r);TROOPS.append(t)
    u.mem_write(CB+0x1000,bytes(0x200));u.mem_write(0x2249738,struct.pack('<Q',CB+0x1400));Q(CB+0x1400+0x10,CB+0x1800);u.mem_write(CB+0x1800,bytes(0x100))
    Q(0x21afcd0,CB+0x1c00);Q(CB+0x1c00,CB+0x1d00);u.mem_write(CB+0x1d00,bytes(0x100))
    put(0,CB+0x1000);u.reg_write(UC_ARM64_REG_SP,SP);u.reg_write(UC_ARM64_REG_LR,END);u.emu_start(0x88ae00,END,count=20000)
    assert u.reg_read(UC_ARM64_REG_PC)==END
    label=struct.unpack('<I',u.mem_read(CB+0x1000+0x98,4))[0];assert label in (0,8)
    return label==0
spots=n=0;half=[0,0];vrows=V.rows('スポット')
for k,o in T.rows('スポット').items():
    L=T.get('スポット',o,'敵勢力_3部') or [];own=list(dict.fromkeys(V.get('スポット',vrows[k],'敵勢力_3部') or []))
    off,on=listed(o,L,len(L)),listed(o,L,len(L),original=True)
    assert off==[place[f] for f in L] and on==[place[f] for f in own],(k,off,on)
    n+=2
    if L:
        spots+=1;kinds=[full([f]) for f in L];assert kinds==[bool(flag[f]) for f in L] and sum(kinds)*2==len(kinds)
        for i in (0,1):half[i]+=kinds.count(bool(i))
        assert all(full([f],1) for f in L);n+=2*len(L)
a,b=next(f for f in F if f.startswith('冥界合戦_')),'冥界猟兵団'
assert full([a,b]) and full([b,a]) and full([a,a]) and not full([b,b])
print('Part 3 mix:',n+4,'cases passed,',spots,'spots; draws that are encounters / full map battles',half)
