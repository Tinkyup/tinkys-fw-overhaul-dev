"""Run the turn 1 stat match (p1rec/army_match_code.py) from the built Mods IPS on made-up units: monsters and other enemies
at 90% of the deployed army's average, named enemies and guests at 100% (owner, 2026-12-23: "Up the percentage to 90%"),
and Eshmel in that average like every deployed roster unit. Then charm_match.py: Charm of enemies with a battalion by the
same rule, on the map and in a command battle, and nobody else's Charm changed.

Real code: the phase start hook, the army average, the match of each unit; persons are the stage's own Person.bin rows. Mocked:
the Elite Enemies gate, the stat getter, the growth rates. A command battle's party is looked up
by the game's own code, waiting in the squad (army list 4), placed in the battle (list 0) or half and half.
Last, rewind_match.py: a history entry of turn 1's Player Phase brings back unmatched enemies and they are matched again."""
from common import *
import json,numpy as np
sys.path[:0]=[str(root/'p1rec'),str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages')]
from unicorn import *
from unicorn.arm64_const import *
from part3_mix_data import Table
stage=work/(work/'latest.txt').read_text().strip()
with (work/'relocations.csv').open(encoding='utf-8-sig') as f:
    moved={int(r['Old'],16):int(r['New'],16) for r in csv.DictReader(f) if r['New'] not in ('','-')}
label={k:moved[v] for k,v in json.loads((root/'p1rec/bak_armymatch/labels.json').read_text()).items() if v in moved}
seg=(root/'deliver195/patch12/seg10').read_bytes();blob=(stage/'Candidates/Mods.ips.disabled').read_bytes();patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k);assert n==4;patch[p-256]=blob[k+6:k+10]
def goes(p,w):return p+4*(((w&0x3ffffff)^0x2000000)-0x2000000) if w>>26==5 else None
SITE,=[p for p,w in patch.items() if goes(p,int.from_bytes(w,'little'))==label['S1']]
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x400000)
image=np.frombuffer(seg[:len(seg)//4*4],'<u4').copy()
for p,w in patch.items():
    if p//4<len(image):image[p//4]=int.from_bytes(w,'little')
image[image==0xd65f0fff]=0xd65f03c0;image[image==0xd503237f]=0xd503201f
u.mem_write(0,image.tobytes())
reg=lambda i:u.reg_read(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i)
put=lambda i,v:u.reg_write(UC_ARM64_REG_X29 if i==29 else UC_ARM64_REG_X0+i,v)
Q=lambda a,v:u.mem_write(a,struct.pack('<Q',v))
P=Table((stage/'Mods/romfs/GameData/Person.bin').read_bytes());row=P.rows('個人')
TURN,POOL,MAP,CLASS,UNITS,PERSONS=0x3000000,0x3001000,0x3010000,0x30b0000,0x3100000,0x3200000;SP=0x33f0000
GROWTH=[0,40,30,40,40,30,40,30,40];stats={}
def back(v):put(0,v&0xffffffff);u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
def hook(u,pc,size,_):
    if pc==label['E']:back(switch)
    elif pc==REFRESH:back(0x1234)
    elif pc==0x6d77a0:back(GROWTH[u.mem_read(reg(1),1)[0]])
    else:
        i=u.mem_read(reg(1),1)[0];own,gear=stats[reg(0)];d=struct.unpack('<h',u.mem_read(reg(0)+0x1d4+2*i,2))[0]
        flag=reg(2)&1
        for k in range(1,18):put(k,0xdead0000+k)
        back(own[i]+d+(gear[i] if flag else 0))
from rewind_match import RESTORED,REFRESH
switch=1
for p in (label['E'],0x6d77a0,0x6dec90,REFRESH):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
def total(a):
    own,gear=stats[a];d=struct.unpack('<8h',u.mem_read(a+0x1d4,16));return sum(own[1:8])+sum(gear[1:8])+sum(d[1:])
def battle(army,foes,guests=(),turn=1):
    """each unit: (PID, monster class, own stats HP..Res, gear)"""
    u.mem_write(TURN,bytes(0x100));u.mem_write(TURN+0x1a,struct.pack('<H',turn));Q(0x224a340,TURN);Q(0x224a358,POOL);Q(POOL+0x38,MAP)
    u.mem_write(CLASS+0x31,b'\0');u.mem_write(CLASS+0x131,b'\3');stats.clear();n=0;out=[]
    for head,units in ((0x87be0,list(army)+list(guests)),(0x87bf8,foes),(0x87c10,())):
        chain=[]
        for pid,monster,own,gear,*lead in units:
            a,p=UNITS+0x800*n,PERSONS+0x400*n;n+=1
            u.mem_write(a,bytes(0x800));u.mem_write(p,bytes(P.K.data[row[pid]:row[pid]+0x300]))
            Q(a+0x188,p);Q(a+0x190,CLASS if monster else CLASS+0x100);u.mem_write(a+0x1ec,struct.pack('<h',own[0]+gear[0]))
            u.mem_write(a+0x798,bytes([lead[0] if lead else 0]));u.mem_write(a+0x270,bytes([lead[1] if lead else 0]))
            stats[a]=(own,gear);chain.append(a)
        Q(MAP+head,chain[0] if chain else 0)
        for a,b in zip(chain,chain[1:]+[0]):Q(a+0x1b0,b)
        out.append(chain)
    for i in range(30):put(i,0x5555*(i+1))
    keep=[reg(i) for i in range(19,30)];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(SITE,SITE+4,count=2000000)
    assert u.reg_read(UC_ARM64_REG_PC)==SITE+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
    return out
def unit(pid,sum7,monster=0,hp=100,gear=0):
    own=[hp]+[sum7//7+(k<sum7%7) for k in range(7)]+[50];return pid,monster,own,[0,gear]+[0]*7
def charm(a):return stats[a][0][8]+stats[a][1][8]+struct.unpack('<h',u.mem_read(a+0x1e4,2))[0]
def leader(x,cha,gear=0,legion=1,boon=0):
    """the same unit with a Charm, a battalion and the Hard flag that adds the boon's levels"""
    pid,monster,own,g=x;return pid,monster,own[:8]+[cha],g[:8]+[gear],legion,boon
cases=0
def near(a,want):
    global cases;cases+=1;assert abs(total(a)-want)<=4,(total(a),want)
VULTURE,SOLDIER='PID_EN_第3部_冥界サンドヴィーグル2','PID_EN_冥界歩行兵士2'
for pid in (VULTURE,SOLDIER):assert not P.K.data[row[pid]+0x31]&1 and not P.get('個人',row[pid],'相対成長')
named=next(k for k,o in row.items() if k and struct.unpack_from('<H',P.K.data,o+0x22e)[0] and not P.K.data[o+0x31]&1 and not P.get('個人',o,'相対成長'))
# the nine units of autosave 008 with their totals, then Eshmel (733)
army=[unit(p,s-5,gear=5) for p,s in (('PID_レダ',677),('PID_カイ',691),('PID_セオドラ',654),('PID_FW_ライラー',777),('PID_アナトリア',631),
     ('PID_ベルトラン',567),('PID_オルヘル',689),('PID_ディートリヒ',624),('PID_タリムーン',686))]
eshmel=unit('PID_イシュマール',733)
for team in (army,[eshmel]+army,army+[eshmel],[eshmel],army[:3]):
    A=sum(sum(x[2][1:8])+sum(x[3][1:8]) for x in team)//len(team)
    mine,foes,_=battle(team,[unit(VULTURE,335,1),unit(SOLDIER,500),unit(SOLDIER,900),unit(named,500),unit(VULTURE,1000,1)])
    for a,want in zip(foes,(A*90//100,A*90//100,A*90//100,A,1000)):near(a,want)
    for a,x in zip(mine,team):assert total(a)==sum(x[2][1:8])+sum(x[3][1:8]);cases+=1
both=[sum(sum(x[2][1:8])+sum(x[3][1:8]) for x in t)//len(t) for t in (army,[eshmel]+army)]
chain=battle(army,[unit(VULTURE,335,1)],turn=2);assert total(chain[1][0])==335;cases+=1

# Charm: the save's ten, average 106 shown (two of them with a Charm bonus from gear)
CHA=(146,137,77,97,123,96,97,105,108,82);full=[leader(x,c-3*(k<2),3*(k<2),1) for k,(x,c) in enumerate(zip([eshmel]+army,CHA))]
avg=sum(CHA)//10;OFFSET=next(k for k,o in row.items() if k and not P.K.data[o+0x31]&1 and not P.get('個人',o,'固定成長') and (P.get('個人',o,'相対成長') or 0)>=5 and not struct.unpack_from('<H',P.K.data,o+0x22e)[0])
extra=P.get('個人',row[OFFSET],'相対成長');W=avg*90//100;trunc=lambda v:int(v*40/100)
foes=[(leader(unit(SOLDIER,500),30),W),(leader(unit(SOLDIER,500),200),W),(leader(unit(SOLDIER,500),30,6),W),(leader(unit(SOLDIER,500),30,0,0),30),
      (leader(unit(named,500),30),avg),(leader(unit(named,500),30,0,0),30),(leader(unit(VULTURE,335,1),30),W),(leader(unit(VULTURE,335,1),140),140),
      (leader(unit(OFFSET,500),30),W+trunc(extra)),(leader(unit(SOLDIER,500),30,0,1,1),W+trunc(5))]   # 5 = the boon's levels with no save loaded
guest=[leader(unit(SOLDIER,500),30)]
def cha(a,want):
    global cases;cases+=1;assert charm(a)==want,(charm(a),want)
mine,them,_=battle(full,[f for f,_ in foes],guest)
for a,(f,want) in zip(them,foes):cha(a,want)
for a,(f,_) in zip(them[:2],foes):near(a,sum(sum(x[2][1:8])+sum(x[3][1:8]) for x in full)//10*90//100)
for a,c in zip(mine,CHA+(30,)):cha(a,c)
again=[bytes(u.mem_read(a+0x1e4,2)) for a in them];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(SITE,SITE+4,count=2000000)
assert again==[bytes(u.mem_read(a+0x1e4,2)) for a in them];cases+=1
# a command battle: party requests, another request type, a request without a unit; the enemy is finished at S3
S3,=[p for p,w in patch.items() if goes(p,int.from_bytes(w,'little'))==label['S3']]
REQ,LIST,MASK=0x3300000,0x3301000,0x3302000;Q(0x21b34f0,MASK);u.mem_write(MASK,struct.pack('<I',0x10))   # the game's mask
def place(party,front):
    """the first `front` units of the party in list 0, the rest still in list 4"""
    Q(0x224a358,POOL)
    for k in range(10):Q(MAP+0x87be0+0x18*k,0);u.mem_write(MAP+0x87bf0+0x18*k,bytes([k]))
    for k,chain in ((0,party[:front]),(4,party[front:])):
        Q(MAP+0x87be0+0x18*k,chain[0] if chain else 0)
        for a,b in zip(chain,chain[1:]+[0]):Q(a+0x1b0,b);Q(a+0x1b8,MAP+0x87be0+0x18*k)
for team,front in [(t,k) for t in (full,full[:3]) for k in (0,2,len(t))]:
    for f,want in foes[:6]+[(guest[0],None)]:
        party,(foe,),_=battle(team,[f],turn=2);place(party,front);n=len(party);A=sum(c for c,_ in zip(CHA,team))//n
        u.mem_write(LIST,bytes(0x58*(n+2)))
        for k,a in enumerate(party+[foe,party[0]]):
            person=struct.unpack('<Q',u.mem_read(a+0x188,8))[0];Q(LIST+0x58*k,person);u.mem_write(LIST+0x58*k+0x4c,bytes([k!=n+1]))
            u.mem_write(LIST+0x58*k+0x40,struct.pack('<I',int(k==n)))
        u.mem_write(0x2296c28,b'\1');Q(0x2296b98,LIST);Q(0x2296ba0,LIST+0x58*(n+2))
        u.mem_write(REQ+0x40,struct.pack('<I',1 if want is not None else 0))
        for i in range(30):put(i,0x5555*(i+1))
        put(20,foe);put(23,REQ);keep=[reg(i) for i in range(19,30)];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(S3,S3+4,count=2000000)
        assert u.reg_read(UC_ARM64_REG_PC)==S3+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
        cha(foe,30 if want is None or not f[4] else A if f[0]==named else A*90//100)
        T=sum(sum(x[2][1:8])+sum(x[3][1:8]) for x in team)//n
        if want is not None:near(foe,T if f[0]==named else T*90//100)
# a rewind: the units, turn and phase of the entry are back, the match has not run on them
def rewind(turn,phase,team,foes,guests=()):
    out=battle(team,foes,guests,turn=9)   # turn 9: S1 leaves them as they are
    u.mem_write(TURN+0x18,bytes([phase]));u.mem_write(TURN+0x1a,struct.pack('<H',turn));restore();return out
split=lambda o:(o[0][:10],o[1],o[0][10:])
def restore():
    for i in range(30):put(i,0x5555*(i+1))
    keep=[reg(i) for i in range(19,30)];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(RESTORED,RESTORED+4,count=2000000)
    assert u.reg_read(UC_ARM64_REG_PC)==RESTORED+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep and reg(0)==0x1234
BANDIT='PID_EN_刃鳴り_斧盗賊';A=sum(sum(x[2][1:8])+sum(x[3][1:8]) for x in full)//10;own=P.get('個人',row[BANDIT],'相対成長') or 0
lost=[leader(unit(BANDIT,400,hp=190),30),unit(SOLDIER,900),unit(named,500),unit(VULTURE,335,1),unit(VULTURE,1000,1)];ally=[unit(SOLDIER,500)]
for turn,phase,on in ((1,0,1),(1,1,1),(2,0,1),(1,0,0)):
    switch=on;hit=turn==1 and phase==0 and on
    mine,them,friend=split(rewind(turn,phase,full,lost,ally))
    for a,was,want in zip(them,(400,900,500,335,1000),(A*90//100+sum(GROWTH[1:8])*own//100,A*90//100,A,A*90//100,1000)):
        if hit:near(a,want)
        else:assert total(a)==was;cases+=1
    cha(them[0],W+trunc(own) if hit else 30)
    if hit:near(friend[0],A)
    else:assert total(friend[0])==500;cases+=1
    for a,x in zip(mine,full):assert total(a)==sum(x[2][1:8])+sum(x[3][1:8]);cases+=1
    if hit:   # restored again: nothing changes
        state=[bytes(u.mem_read(a+0x1d4,18)) for a in them];restore();seen=total(them[0]);assert state==[bytes(u.mem_read(a+0x1d4,18)) for a in them];cases+=1
switch=1
print('Army match:',cases,'cases passed. Autosave 008 average without / with Eshmel',both,', monsters',[v*90//100 for v in both],'( at 80%',[v*80//100 for v in both],')')
print('Rewind to turn 1: bandit captain 400 to',seen,', own level offset',own)
print('Charm: average',avg,', enemy with a battalion',W,', named',avg)
