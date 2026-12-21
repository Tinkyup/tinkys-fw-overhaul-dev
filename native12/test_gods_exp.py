"""Compare who earns battle EXP in 131072 with the patched 1.2 code.

Runs the old inline checks and the new classifier and apply gate on real
Person rows. Only the skill lookup is replaced.
"""
from tables12 import *
import gods
import numpy as np
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
dest=work/(work/'latest.txt').read_text().strip()
seg=[(root/f'deliver195/patch12/seg{k}0').read_bytes() for k in (0,1)]
patch={}
for f in ['relocations','extra-words']:
    with (work/(f+'.csv')).open(encoding='utf-8-sig') as h:
        for r in csv.DictReader(h):
            if r['Module'].startswith('Mods/') and r['Word']:
                patch[int(r.get('New',r.get('Address')),16)]=int(r['Word'],16)
stock=np.frombuffer(seg[1][:len(seg[1])&~3],'<u4')
fixed=gods.words(stock)
assert all(patch.get(a)==w for a,w in fixed.items()),'missing words'

def machine(k,skip=()):
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    u.mem_map(0,0x3000000)
    u.mem_write(0,seg[k])
    if k:
        for a,w in patch.items():
            if a not in skip:u.mem_write(a,struct.pack('<I',w))
    return u
unit,person,ref,link,force,tab,pool=range(0x2300000,0x2370000,0x10000)
GUEST,FROZEN=1111,2222
def put(u,p,v):u.mem_write(p,struct.pack('<Q',v))
def run(u,k,start,stops,row,reuse,side,guest,regs):
    for a in (unit,person,ref,link,force,tab,pool):u.mem_write(a,bytes(0x1000))
    u.mem_write(person,row)
    put(u,person+0x18,link)
    if reuse is not None:
        u.mem_write(ref,reuse)
        put(u,link+0x720,ref)
    put(u,unit+0x188,person)
    put(u,unit+0x1b8,force)
    put(u,unit+0x4000,unit)
    u.mem_write(force+0x10,bytes([side]))
    put(u,(0x216b370,0x21b10a0)[k],tab)
    u.mem_write(tab,struct.pack('<I',GUEST))
    u.mem_write(tab+0x15c,struct.pack('<I',FROZEN))
    put(u,(0x216aed0,0x21b0c00)[k],pool)
    u.reg_write(UC_ARM64_REG_SP,0x2400000)
    u.reg_write(UC_ARM64_REG_LR,0x2500000)
    for r,v in regs.items():u.reg_write(UC_ARM64_REG_X0+r,v)
    seen=[]
    def step(u,pc,*args):
        if pc==(0x8534f0,0x853790)[k]:
            q=int.from_bytes(u.mem_read(u.reg_read(UC_ARM64_REG_X1),4),'little')&0x7fff
            assert q in (GUEST,FROZEN)
            u.reg_write(UC_ARM64_REG_X0,int(q==GUEST and guest))
            u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
        elif pc in stops:
            seen.append(pc)
            u.emu_stop()
    h=u.hook_add(UC_HOOK_CODE,step)
    u.emu_start(start,0x2500000,count=600)
    u.hook_del(h)
    assert seen,hex(start)
    return seen[0]
def before(u,*case):
    return {0x7b80e4:'shared',0x7b813c:'own',0x7b817c:'none'}[run(u,0,0x7b8038,(0x7b80e4,0x7b813c,0x7b817c),*case,{24:unit,22:unit,19:unit})]
def after(u,*case):
    run(u,1,0x8cde40,(0x8cdee4,),*case,{0:unit})
    return ('none','own','shared')[u.reg_read(UC_ARM64_REG_X0)&255]
def paid(u,*case):
    return run(u,1,0x8cdd20,(0x7ff660,0x8cde30),*case,{0:unit+0x4000,1:unit})==0x7ff660

previous,unfixed,now=machine(0),machine(1,fixed),machine(1)
tables={n:SK(dest/'Mods/romfs/GameData'/(n+'.bin')) for n in ('Person','Person_P2')}
def row(name,pid):
    t=tables[name]
    o=t.o(pid)
    return bytes(t.K.data[o:o+t.t['rs']])
recruits=['PID_'+n for n in ('ジュラ','マーズ','スミルノス','クレール','カーラ','アウロラ','フォトナ')]
for name,pids in [('Person',recruits),('Person_P2',['PID_ジュラ','PID_スミルノス','PID_アウロラ'])]:
    for pid in pids:
        r=row(name,pid)
        assert r[0x34]==3,pid
        case=(r,None,0,False)
        assert before(previous,*case)=='own' and after(unfixed,*case)=='shared' and not paid(unfixed,*case),pid
        assert after(now,*case)=='own' and paid(now,*case),pid
        case=(r,None,0,True)
        assert before(previous,*case)==after(now,*case)=='shared' and not paid(now,*case),pid
print('7 recruited gods and 3 P2 rows earn their own EXP. With SID_ゲスト they still do not')
for pid in ['PID_カイ','PID_アンナ','PID_ソレル','PID_ベルトラン']:
    case=(row('Person',pid),None,0,False)
    assert before(previous,*case)==after(unfixed,*case)==after(now,*case)=='own' and paid(now,*case),pid
for pid in ['PID_SC30_03_アスワン','PID_SC30_06_イシュマール']:
    case=(row('Person',pid),None,0,True)
    assert before(previous,*case)==after(now,*case)=='shared' and not paid(now,*case),pid
print('Other recruits and real guests are unchanged')
# A person can borrow the rank of another one through the link at +0x18.
for guest in (False,True):
    case=(row('Person','PID_SC11_11_アウロラ'),row('Person','PID_アウロラ'),0,guest)
    assert before(previous,*case)==after(now,*case)
people=collections.defaultdict(list)
for pid in tables['Person'].rows:people[row('Person',pid)[0x34]].append(pid)
assert set(people)=={0,1,2,3}
total=changed=0
for rank,pids in people.items():
    for pid in pids[:3]:
        for side in range(10):
            for guest in (False,True):
                case=(row('Person',pid),None,side,guest)
                a=before(previous,*case)
                assert after(now,*case)==a,(pid,side,guest)
                total+=1
                changed+=after(unfixed,*case)!=a
assert changed
print(total,'combinations of rank, side and guest skill match 131072.',changed,'differ without the fix')
for a in fixed:
    r=(int(stock[a//4])>>5)&31
    for u,want in ((unfixed,[0,0,0,1]),(now,[0]*4)):
        got=[]
        for v in range(4):
            u.reg_write(UC_ARM64_REG_X0+r,v)
            u.emu_start(a,a+4,count=1)
            got.append(u.reg_read(UC_ARM64_REG_NZCV)>>30&1)
        assert got==want,hex(a)
print(len(fixed),'comparisons treat gods like other recruits')
