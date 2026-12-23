"""Run the old-skirmish-group hooks (skirmish_relevel.py) from the built Mods IPS on made-up units.

Real code: the hooks, the growth routine 0x6d8f60, the Original Difficulty switch, the plate's Hard bonus stub. Mocked:
growth rates, maximum HP, the army average, the variable lookup and the Hard bonus itself (only its call is checked)."""
from common import *
import random,numpy as np,skirmish_relevel as S
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
from outfits import fnv
seg=(root/'deliver195/patch12/seg10').read_bytes()
S.check(seg)
blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=blob[k+6:k+10]
assert set(S.DEPLOY+S.ENTRY)<=patch.keys()
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x100000)
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=int.from_bytes(w,'little')
image[image==0xd65f0fff]=0xd65f03c0;image[image==0xd503237f]=0xd503201f  # retab, pacibsp: no pointer keys here
u.mem_write(0,image.tobytes())
STATE,VARS,PERSON,UNIT,TROOP=[0x3000000+0x4000*i for i in range(5)]
SP=0x30f0000
reg=lambda i:u.reg_read(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i)
put=lambda i,v:u.reg_write(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i,v)
def back(v=None):
    if v is not None:put(0,v)
    u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
GROWTH=[90,35,20,45,30,25,30,20,0];BASE=60
now={};calls=[]
def hook(u,pc,size,_):
    if pc==S.STAT:
        assert u.mem_read(reg(1),1)[0]==0
        v=BASE+struct.unpack('<h',u.mem_read(reg(0)+0x1d4,2))[0]
        for i in range(1,18):put(i,0xdead0000+i)
        back(v)
    elif pc==0x6d77a0:back(GROWTH[u.mem_read(reg(1),1)[0]])
    elif pc==S.AVERAGE:
        assert reg(0)==STATE+0x800;back(now['average'])
    elif pc==0x65cd00:
        v=now['vars'].get(struct.unpack('<Q',u.mem_read(reg(1),8))[0])
        if v is not None:u.mem_write(VARS+0x20,struct.pack('<I',v))
        back(0 if v is None else VARS)
    elif pc==S.BONUS:calls.append(reg(0));back()
for p in (S.STAT,0x6d77a0,S.AVERAGE,0x65cd00,S.BONUS):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
def start(stored,average,original=False,hard=0,bonus=None):
    u.mem_write(STATE,bytes(0x100));u.mem_write(0x224ab10,struct.pack('<Q',STATE))
    for off,v in ((0x18,0 if average is None else STATE+0x800),(0x30,STATE+0x900)):u.mem_write(STATE+off,struct.pack('<Q',v))
    u.mem_write(STATE+0x44,struct.pack('<I',stored));u.mem_write(STATE+0xd,bytes([hard]))
    now.update(average=average,vars={})
    if original:now['vars'][fnv('因果報酬_レベル_6章以降')]=1
    if bonus is not None:now['vars'][fnv('因果報酬_レベル_8章以降')]=bonus
def deploy(site,level,stored,average,roster=False,hp=None,**k):
    start(stored,average,**k)
    u.mem_write(PERSON,bytes(0x300));u.mem_write(PERSON+0x31,bytes([roster]))
    u.mem_write(UNIT,bytes((7*i+3)&255 for i in range(0x8b0)));u.mem_write(UNIT+0x188,struct.pack('<Q',PERSON))
    stats=[g*(level-1)//100 for g in GROWTH];full=BASE+stats[0]
    u.mem_write(UNIT+0x1d4,struct.pack('<9h',*stats));u.mem_write(UNIT+0x1ec,struct.pack('<h',full if hp is None else hp));u.mem_write(UNIT+0x1f2,bytes([level]))
    before,state=(bytes(u.mem_read(*r)) for r in ((UNIT,0x8b0),(STATE,0x100)))
    for i in range(19,30):put(i,0x3333*i)
    put(23 if site==S.DEPLOY[0] else 21,UNIT);keep=[reg(i) for i in range(19,30)]
    u.reg_write(UC_ARM64_REG_SP,SP);calls.clear()
    u.emu_start(site-4,site+4,count=100000)
    assert u.reg_read(UC_ARM64_REG_PC)==site+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
    assert calls==[UNIT] and bytes(u.mem_read(STATE,0x100))==state
    after=bytes(u.mem_read(UNIT,0x8b0))
    assert {i for i in range(0x8b0) if before[i]!=after[i]}<=set(range(0x1d4,0x1e6))|{0x1ec,0x1ed,0x1f2}
    new=struct.unpack('<9h',after[0x1d4:0x1e6])
    assert [b-a for a,b in zip(stats,new)]==[g*(after[0x1f2]-level)//100 for g in GROWTH]
    return after[0x1f2],struct.unpack('<h',after[0x1ec:0x1ee])[0],BASE+new[0],full
n=0
for site in S.DEPLOY:
    for level,stored,average,want in ((107,130,130,131),(127,130,130,131),(131,130,130,131),(140,130,130,140),(1,1,1,2),(5,0,None,5),
            (107,126,130,131),(107,130,126,131),(107,130,None,131),(250,255,255,255),(255,255,255,255),(200,254,254,255)):
        r=deploy(site,level,stored,average);assert r[0]==want and r[1]==r[2],(level,stored,average,r);n+=1
    r=deploy(site,107,130,130,hp=40);assert r[0]==131 and r[1]==40+r[2]-r[3]
    r=deploy(site,107,130,130,hp=0);assert r[:2]==(131,0)
    assert deploy(site,107,130,130,original=True)[0]==107
    assert deploy(site,107,130,130,roster=True)[0]==107
    n+=4
random.seed(5)
for _ in range(400):
    level,stored,average=(random.randint(1,255) for _ in range(3))
    r=deploy(random.choice(S.DEPLOY),level,stored,average);assert r[0]==max(level,min(255,max(stored,average)+1)) and r[1]==r[2];n+=1
def entry(site,level,stored,average,roster=False,**k):
    start(stored,average,**k)
    u.mem_write(PERSON,bytes(0x300));u.mem_write(PERSON+0x31,bytes([roster]));u.mem_write(UNIT,bytes(0x8b0))
    u.mem_write(UNIT+0x188,struct.pack('<Q',PERSON));u.mem_write(UNIT+0x1f2,bytes([level]))
    before,state=(bytes(u.mem_read(*r)) for r in ((UNIT,0x8b0),(STATE,0x100)))
    for i in range(30):put(i,0x3333*i)
    put(0 if site==S.ENTRY[0] else 22,UNIT);keep=[reg(i) for i in range(19,30)]
    u.reg_write(UC_ARM64_REG_SP,SP)
    u.emu_start(site,site+4,count=100000)
    assert u.reg_read(UC_ARM64_REG_PC)==site+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
    assert bytes(u.mem_read(UNIT,0x8b0))==before and bytes(u.mem_read(STATE,0x100))==state
    return reg(8)
for site in S.ENTRY:
    for _ in range(200):
        level,stored,average=(random.randint(1,255) for _ in range(3))
        assert entry(site,level,stored,average)==max(level,min(255,max(stored,average)+1));n+=1
    assert entry(site,107,130,130)==131 and entry(site,5,0,None)==5
    assert entry(site,107,130,130,original=True)==107 and entry(site,107,130,130,roster=True)==107;n+=4
def plate(level,stored,**k):
    start(stored,stored,**k);u.mem_write(TROOP,bytes(0x100));u.mem_write(TROOP+0x50,struct.pack('<I',level))
    for i in range(30):put(i,0x1111*(i+1))
    put(8,TROOP);u.reg_write(UC_ARM64_REG_SP,SP)
    u.emu_start(S.PLATE,S.PLATE+4,count=20000)
    assert u.reg_read(UC_ARM64_REG_PC)==S.PLATE+4 and u.reg_read(UC_ARM64_REG_SP)==SP
    assert all(reg(i)==0x1111*(i+1) for i in range(30) if i not in (8,16,17,21))
    return reg(21)&0xffffffff
for level,stored,k,want in ((107,130,{},131),(131,130,{},131),(140,130,{},140),(107,255,{},255),(107,130,dict(original=True),107),
        (107,130,dict(hard=1,bonus=21),151),(107,130,dict(hard=1,bonus=1),131),(107,250,dict(hard=1,bonus=21),255)):
    got=plate(level,stored,**k);assert got==want,(level,stored,k,got);n+=1
print('Skirmish relevel:',n,'cases passed')
