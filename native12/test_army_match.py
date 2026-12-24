"""Run the turn 1 stat match (p1rec/army_match_code.py) from the built Mods IPS on made-up units: monsters and other enemies
at 90% of the deployed army's average, named enemies and guests at 100% (owner, 2026-12-23: "Up the percentage to 90%"),
and Eshmel in that average like every deployed roster unit.

Real code: the phase start hook, the army average, the match of each unit; persons are the stage's own Person.bin rows. Mocked:
the Elite Enemies gate, the stat getter, the growth rates."""
from common import *
import numpy as np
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
GROWTH=[0,40,30,40,40,30,40,30,0];stats={}
def back(v):put(0,v&0xffffffff);u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
def hook(u,pc,size,_):
    if pc==label['E']:back(1)
    elif pc==0x6d77a0:back(GROWTH[u.mem_read(reg(1),1)[0]])
    else:
        i=u.mem_read(reg(1),1)[0];own,gear=stats[reg(0)];d=struct.unpack('<h',u.mem_read(reg(0)+0x1d4+2*i,2))[0]
        flag=reg(2)&1
        for k in range(1,18):put(k,0xdead0000+k)
        back(own[i]+d+(gear[i] if flag else 0))
for p in (label['E'],0x6d77a0,0x6dec90):u.hook_add(UC_HOOK_CODE,hook,begin=p,end=p)
def total(a):
    own,gear=stats[a];d=struct.unpack('<8h',u.mem_read(a+0x1d4,16));return sum(own[1:8])+sum(gear[1:8])+sum(d[1:])
def battle(army,foes,guests=(),turn=1):
    """each unit: (PID, monster class, own stats HP..Res, gear)"""
    u.mem_write(TURN,bytes(0x100));u.mem_write(TURN+0x1a,struct.pack('<H',turn));Q(0x224a340,TURN);Q(0x224a358,POOL);Q(POOL+0x38,MAP)
    u.mem_write(CLASS+0x31,b'\0');u.mem_write(CLASS+0x131,b'\3');stats.clear();n=0;out=[]
    for head,units in ((0x87be0,list(army)+list(guests)),(0x87bf8,foes),(0x87c10,())):
        chain=[]
        for pid,monster,own,gear in units:
            a,p=UNITS+0x800*n,PERSONS+0x400*n;n+=1
            u.mem_write(a,bytes(0x800));u.mem_write(p,bytes(P.K.data[row[pid]:row[pid]+0x300]))
            Q(a+0x188,p);Q(a+0x190,CLASS if monster else CLASS+0x100);u.mem_write(a+0x1ec,struct.pack('<h',own[0]+gear[0]))
            stats[a]=(own,gear);chain.append(a)
        Q(MAP+head,chain[0] if chain else 0)
        for a,b in zip(chain,chain[1:]+[0]):Q(a+0x1b0,b)
        out.append(chain)
    for i in range(30):put(i,0x5555*(i+1))
    keep=[reg(i) for i in range(19,30)];u.reg_write(UC_ARM64_REG_SP,SP);u.emu_start(SITE,SITE+4,count=2000000)
    assert u.reg_read(UC_ARM64_REG_PC)==SITE+4 and u.reg_read(UC_ARM64_REG_SP)==SP and [reg(i) for i in range(19,30)]==keep
    return out
def unit(pid,sum7,monster=0,hp=100,gear=0):
    own=[hp]+[sum7//7+(k<sum7%7) for k in range(7)];return pid,monster,own,[0,gear]+[0]*6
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
    A=sum(sum(x[2][1:])+sum(x[3][1:]) for x in team)//len(team)
    mine,foes,_=battle(team,[unit(VULTURE,335,1),unit(SOLDIER,500),unit(SOLDIER,900),unit(named,500),unit(VULTURE,1000,1)])
    for a,want in zip(foes,(A*90//100,A*90//100,A*90//100,A,1000)):near(a,want)
    for a,x in zip(mine,team):assert total(a)==sum(x[2][1:])+sum(x[3][1:]);cases+=1
both=[sum(sum(x[2][1:])+sum(x[3][1:]) for x in t)//len(t) for t in (army,[eshmel]+army)]
chain=battle(army,[unit(VULTURE,335,1)],turn=2);assert total(chain[1][0])==335;cases+=1
print('Army match:',cases,'cases passed. Autosave 008 average without / with Eshmel',both,', monsters',[v*90//100 for v in both],'( at 80%',[v*80//100 for v in both],')')
