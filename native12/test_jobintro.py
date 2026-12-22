"""Run the random title demo hooks from the built Mods IPS on a mocked JobIntro group."""
from common import *
import jobintro
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
seg=(root/'deliver195/patch12/seg10').read_bytes()
jobintro.check(seg)
blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k); assert n==4; patch[p-256]=blob[k+6:k+10]
assert jobintro.GROUP in patch and jobintro.END in patch
STOP=0x2700000; SCENE=0x2300000; GROUP=0x2310000; VEC=0x2320000; ROWS=0x2330000; STATE=0x2340000
def machine(state,tick=0x123456789abc):
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM); u.mem_map(0,0x2800000); u.mem_write(0,seg)
    for p,w in patch.items(): u.mem_write(p,w)
    u.mem_write(0x21b0c40,struct.pack('<Q',STATE)); u.mem_write(STATE+0x10,struct.pack('<4I',*state))
    calls=[]
    def hook(u,pc,size,_):
        if pc==jobintro.TICK:
            calls.append(pc); u.reg_write(UC_ARM64_REG_X0,tick)
            for r in range(1,19):u.reg_write(UC_ARM64_REG_X0+r,0xdead0000+r)  # a call may clobber these
            u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR));return
        if pc in (jobintro.LOCK,jobintro.UNLOCK):
            assert u.reg_read(UC_ARM64_REG_X0)==0x21e6898; calls.append(pc)
            u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
    u.hook_add(UC_HOOK_CODE,hook)
    return u,calls
def group(u,conds,mask):
    rows=[ROWS+0x100*i for i in range(len(conds))]
    for i,(r,c) in enumerate(zip(rows,conds)):
        u.mem_write(r+0x10,struct.pack('<H',0 if i==0 else i)); u.mem_write(r+0x68,struct.pack('<H',c))
    u.mem_write(VEC,b''.join(struct.pack('<Q',r) for r in rows)); u.mem_write(VEC+8*len(rows),bytes(8))
    u.mem_write(GROUP+0x28,struct.pack('<Q',VEC+0x800)); u.mem_write(VEC+0x800,struct.pack('<QQ',VEC,VEC+8*len(rows)))
    u.mem_write(SCENE+0xb8,struct.pack('<H',mask))
    return rows
def shuffle(state,conds,mask,tick=0x123456789abc):
    u,calls=machine(state,tick); rows=group(u,conds,mask)
    regs={r:0x1000+r for r in range(0,18) if r!=8}
    for r,v in regs.items(): u.reg_write(UC_ARM64_REG_X0+r,v)
    for r in range(21,26): u.reg_write(UC_ARM64_REG_X0+r,0x5000+r)
    u.reg_write(UC_ARM64_REG_X8,GROUP); u.reg_write(UC_ARM64_REG_X20,SCENE); u.reg_write(UC_ARM64_REG_SP,0x2600000)
    u.emu_start(jobintro.GROUP,jobintro.GROUP+4,count=200000)
    assert u.reg_read(UC_ARM64_REG_PC)==jobintro.GROUP+4 and u.reg_read(UC_ARM64_REG_SP)==0x2600000
    assert all(u.reg_read(UC_ARM64_REG_X0+r)==v for r,v in regs.items()),'caller registers'
    assert all(u.reg_read(UC_ARM64_REG_X0+r)==0x5000+r for r in range(21,26)),'saved registers'
    assert struct.unpack('<Q',u.mem_read(SCENE+0xc0,8))[0]==GROUP
    order=list(struct.unpack(f'<{len(rows)}Q',u.mem_read(VEC,8*len(rows))))
    st=struct.unpack('<4I',u.mem_read(STATE+0x10,16))
    return [rows.index(r) for r in order],calls,st
def eligible(c,mask):
    return all(not (c>>b)&1 or (mask>>b)&1 for b in range(11))
# Seven vanilla-like rows, then a large pool with mixed conditions.
conds=[0]+[0,2,2,8,16,72,0,1,4,8,16,0,2,64,8]*8
seen=set(); state=(0x12345678,0x9abcdef0,0x0fedcba9,0x87654321)
for mask in (0,2|4,2|4|8,0x7ff):
    for trial in range(6):
        order,calls,state=shuffle(state,conds,mask)
        assert order[0]==0 and sorted(order)==list(range(len(conds))),'permutation with row 0 first'
        ok=[i for i in order[1:] if eligible(conds[i],mask)]
        assert order[1:1+len(ok)]==ok,'eligible rows first'
        assert calls==[jobintro.TICK,jobintro.LOCK,jobintro.UNLOCK]
        seen.add(tuple(order[1:7]))
    print('mask',hex(mask),'eligible',len(ok),'first six',order[1:7])
assert len(seen)==24,'every draw differs'
# The same RNG state at boot with another tick gives another order; the same tick repeats it.
fixed=(0x12345678,0x9abcdef0,0x0fedcba9,0x87654321)
orders={tuple(shuffle(fixed,conds,0x7ff,t)[0]) for t in (1,2,0x5f5e100,0xffffffffffff)}
assert len(orders)==4,'tick changes the order'
assert shuffle(fixed,conds,0x7ff,7)[0]==shuffle(fixed,conds,0x7ff,7)[0]
# Short groups are not shuffled and draw nothing.
order,calls,_=shuffle(state,[0,0],0); assert order==[0,1] and calls==[]
# The cap: a group of n rows ends at index min(n, CAP).
for n,index,ends in [(5,5,True),(5,4,False),(40,7,True),(40,6,False),(7,7,True)]:
    u,_=machine(state); group(u,[0]*n,0)
    u.mem_write(SCENE+0xc0,struct.pack('<Q',GROUP)); u.mem_write(SCENE+0xc8,struct.pack('<i',index))
    u.reg_write(UC_ARM64_REG_X0,SCENE); u.reg_write(UC_ARM64_REG_X30,STOP)
    u.emu_start(0xa25300,0xa2531c,count=100)
    nz=u.reg_read(UC_ARM64_REG_NZCV); n_,v_=(nz>>31)&1,(nz>>28)&1
    assert (n_==v_)==ends,(n,index)
    assert u.reg_read(UC_ARM64_REG_X9)==min(n,jobintro.CAP)
print('random title demo: shuffle, eligibility order, lock pairing, registers and cap passed')
# Story gating on the built table: run the game's row check (0x14ca7d0) on every row of the
# staged JobIntro.bin. For each progress mask, a group may show a new row only if a vanilla
# row of its gate set with the same unit, and one with the same class, could show then too.
import jobintro_table
from tables12 import IsFile
stage=work/(work/'latest.txt').read_text().strip()
rel='romfs/GameData/JobIntro.bin'
_,new=jobintro_table.groups(IsFile((stage/'Mods'/rel).read_bytes()))
_,van=jobintro_table.groups(IsFile((stage/'before-jobintro'/rel).read_bytes()))
u,_=machine(state)
ROW=0x2350000
def check(cond,mask):
    u.mem_write(ROW+0x10,struct.pack('<H',1)); u.mem_write(ROW+0x68,struct.pack('<H',cond))
    u.mem_write(SCENE+0xb8,struct.pack('<H',mask))
    u.reg_write(UC_ARM64_REG_X0,ROW); u.reg_write(UC_ARM64_REG_X1,SCENE+0xb8)
    u.reg_write(UC_ARM64_REG_X30,STOP); u.reg_write(UC_ARM64_REG_SP,0x2600000)
    u.emu_start(jobintro.ELIGIBLE,STOP,count=2000)
    return u.reg_read(UC_ARM64_REG_X0)&1
conds=sorted({r[7] for g in (new,van) for _,rows in g for _,r in rows[1:]})
masks=sorted({0,0x7ff}|{c for c in conds})
seen={(c,m):check(c,m) for c in conds for m in masks}
for (c,m),ok in seen.items():assert ok==eligible(c,m),(c,m)
gate=lambda rows:tuple(rows[0][1][3:6])
fresh=[]
for m in masks:
    for (h,rows),(_,vrows) in zip(new,van):
        assert rows[0][1]==vrows[0][1]
        vis=[r for g in van if gate(g[1])==gate(rows) for _,r in g[1][1:] if seen[r[7],m]]
        for _,r in rows[1:]:
            if not seen[r[7],m]:continue
            assert any(v[0]==r[0] for v in vis) or (r[7]&jobintro_table.EXTRA and any(v[7]&jobintro_table.EXTRA for v in vis)),(m,r[:2])
            # A class no vanilla row shows (jobintro_table.ADDED) needs what the vanilla rank-4 rows need (条件 8).
            assert any(v[1]==r[1] for v in vis) or (r[1] in jobintro_table.ADDED and any(v[7]==8 for v in vis)),(m,r[:2])
    if m==0:fresh=[sum(seen[r[7],0] for _,r in rows[1:]) for _,rows in new]
assert fresh[:3]==[len(rows)-1 for _,rows in new[:3]] and not any(fresh[3:]),fresh
shown={r[1] for _,rows in new for _,r in rows[1:]}
assert set(jobintro_table.ADDED)<=shown,set(jobintro_table.ADDED)-shown
print('story gating: masks',len(masks),'rows',sum(len(rows)-1 for _,rows in new),'no-progress mask shows groups 0-2 only',fresh)
# Mounts and weapons: every mounted row rides one mount of its class's own kind (with a coat
# AssetTable has for it), and every row's item is one arms() allows, or the class's vanilla item.
gd=stage/'Mods/romfs/GameData'
ride=jobintro_table.mounts(gd)
pick,pool,items,types,ok,base=jobintro_table.arms(gd)
P=jobintro_table.SK(gd/'Person.bin');J=jobintro_table.SK(gd/'Job.bin');I=jobintro_table.SK(gd/'Item.bin')
own={r[1]:set() for _,rows in van for _,r in rows[1:]}
for _,rows in van:
    for _,r in rows[1:]:own[r[1]].add(r[2])
for j,i in jobintro_table.ADDED.items():own[j]={i}
kinds={};tally={}
for _,rows in new:
    for _,r in rows[1:]:
        rids=[k for k in r[6] if k.startswith('RID_')]
        if r[1] in ride:
            [rid]=rids;coat=[k for k in r[6] if k.startswith('柄')]
            assert rid in ride[r[1]] and (coat[0] if coat else None) in ride[r[1]][rid],(r[1],r[6])
            kinds.setdefault(r[1],set()).add(rid)
        sx='女' if (P.get(r[0],32)==2 if jobintro.MARK not in r[6] else '女' in r[6]) else '男'
        allowed=set(pool(r[1],sx,jobintro_table.TIER.get(J.get(r[1],3),4)))|own[r[1]]
        assert r[2] in allowed,(r[0],r[1],r[2])
        assert r[2] in jobintro_table.FISTS or any(I.get(r[2],4) in pick.allow(r[1],I.get(v,4)) for v in own[r[1]]) or (r[2] in own[r[1]] and not pool(r[1],sx,jobintro_table.TIER.get(J.get(r[1],3),4))),(r[1],r[2])
        if r[1]=='JID_バイヴ・カハ':assert I.get(r[2],4)==jobintro_table.BLACK,r[2]
        if r[1]=='JID_ジ・エターナル':assert I.get(r[2],4)==2,r[2]
        tally.setdefault(r[1],set()).add(I.get(r[2],4))
print('mounts: mounted classes',len(ride),'shown with',sum(len(v)>1 for v in kinds.values()),'having 2+ mounts;',
      'weapons: classes with 2+ weapon types',sum(len(v)>1 for v in tally.values()),'of',len(tally))
# Ishmal's look in the demo: with the mark in the key set, 0x7efba0 gets a copy built from the
# row's keys; without it, the save's own look, unchanged.
from outfits import fnv
SET=0x2259db0;LOOKS=0x2360000;BUCKETS=0x2370000;NODES=0x2378000
def avatar(keys,shared=()):
    u,_=machine(state)
    got=[]
    def hook(u,pc,size,_):
        if pc==jobintro.AVATAR_KEYS:
            x0=u.reg_read(UC_ARM64_REG_X0);got.append((x0,bytes(u.mem_read(x0+0x20,8))))
            u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
    u.hook_add(UC_HOOK_CODE,hook,begin=jobintro.AVATAR_KEYS,end=jobintro.AVATAR_KEYS)
    node=NODES
    for table,vec,words in ((0x18,0x30,keys),(0x60,0x78,shared)):
        base=BUCKETS+(0 if table==0x18 else 0x8000)
        u.mem_write(SET+table,struct.pack('<Q',base))
        u.mem_write(SET+vec,struct.pack('<QQ',0x100,0x100+8*len(words)))
        for t in words:
            h=fnv(t);slot=base+8*(h&0xfff)
            nxt=struct.unpack('<Q',u.mem_read(slot,8))[0]
            u.mem_write(node,struct.pack('<QQ',h,nxt));u.mem_write(slot,struct.pack('<Q',node));node+=16
    save=bytes([1,1,3,7,5,0,0,0])
    u.mem_write(LOOKS+0x20,save)
    u.reg_write(UC_ARM64_REG_X0,LOOKS);u.reg_write(UC_ARM64_REG_X30,STOP);u.reg_write(UC_ARM64_REG_SP,0x2600000)
    u.reg_write(UC_ARM64_REG_X19,0x5019);u.reg_write(UC_ARM64_REG_X20,0x5020)
    u.emu_start(jobintro.AVATAR,jobintro.AVATAR+4,count=20000)
    assert u.reg_read(UC_ARM64_REG_SP)==0x2600000 and u.reg_read(UC_ARM64_REG_X19)==0x5019 and u.reg_read(UC_ARM64_REG_X20)==0x5020
    assert bytes(u.mem_read(LOOKS+0x20,8))==save,'the save look is never written'
    [(ptr,look)]=got
    return ptr,look
ptr,look=avatar(['AID_イシュマール','デフォルト衣装'])
assert ptr==LOOKS,'no mark: the save look'
ptr,look=avatar([jobintro.MARK,'女','身体C','頭部B','肌色5','髪色2'])
assert ptr!=LOOKS and look[:5]==bytes([2,2,1,4,1]) and look[5:]==bytes(3),look
ptr,look=avatar(['身体E','男'],shared=[jobintro.MARK,'頭部D','肌色12','髪色8'])
assert ptr!=LOOKS and look[:5]==bytes([1,4,3,11,7]),look
print('avatar look: mark, row keys and save untouched passed')
