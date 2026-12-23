"""Run the random title demo hooks from the built Mods IPS on a mocked JobIntro group."""
from common import *
import jobintro
sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
from unicorn import *
from unicorn.arm64_const import *
seg=(root/'deliver195/patch12/seg10').read_bytes()
jobintro.check(seg)
import os
# JI_STAGE: a stage other than latest.txt's (a test build while the latest stage is another one's).
_stagename=os.environ.get('JI_STAGE') or (work/'latest.txt').read_text().strip()
blob=(work/_stagename/'Candidates/Mods.ips.disabled').read_bytes()
patch={}
for k in range(5,len(blob)-4,10):
    p,n=struct.unpack_from('>IH',blob,k); assert n==4; patch[p-256]=blob[k+6:k+10]
assert jobintro.GROUP in patch and jobintro.END in patch
STOP=0x2700000; SCENE=0x2300000; GROUP=0x2310000; VEC=0x2320000; ROWS=0x2330000; STATE=0x2340000
def machine(state,tick=0x123456789abc):
    u=Uc(UC_ARCH_ARM64,UC_MODE_ARM); u.mem_map(0,0x2800000); u.mem_write(0,seg); u.mem_map(0x3000000,0x800000)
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
# The cap: a group of n rows ends at index min(n, SHOW). At the end, while fewer than RUN
# showings have played, ProcMainSeq+0x98 becomes 0xf (next run of the demo) and the count in
# LAST's upper half grows; at RUN +0x98 keeps the title's 1 and the count resets.
MAIN=0x2360000; INPUT=0x2370000
def cap(n,index,last,inp=None,cc=0):
    u,_=machine(state); group(u,[0]*n,0)
    u.mem_write(SCENE+0xc0,struct.pack('<Q',GROUP)); u.mem_write(SCENE+0xc8,struct.pack('<i',index))
    u.mem_write(SCENE+0xcc,bytes([cc]))
    u.mem_write(jobintro.MAINSEQ,struct.pack('<Q',MAIN)); u.mem_write(MAIN+0x98,struct.pack('<I',1))
    u.mem_write(jobintro.LAST,struct.pack('<I',last))
    if inp is None: u.mem_write(0x226e400,bytes(8))
    else:
        u.mem_write(0x226e400,struct.pack('<Q',INPUT)); u.mem_write(INPUT+0x98,bytes([inp[0]])); u.mem_write(INPUT+0x9c,struct.pack('<I',inp[1]))
    u.reg_write(UC_ARM64_REG_X0,SCENE); u.reg_write(UC_ARM64_REG_X30,STOP)
    u.emu_start(0xa25300,0xa2531c,count=200)
    assert u.reg_read(UC_ARM64_REG_PC)==0xa2531c and u.reg_read(UC_ARM64_REG_X0)==SCENE
    nz=u.reg_read(UC_ARM64_REG_NZCV); n_,v_=(nz>>31)&1,(nz>>28)&1
    assert u.reg_read(UC_ARM64_REG_X9)==min(n,jobintro.SHOW) and u.reg_read(UC_ARM64_REG_X8)&0xffffffff==index
    return n_==v_,struct.unpack('<I',u.mem_read(MAIN+0x98,4))[0],struct.unpack('<I',u.mem_read(jobintro.LAST,4))[0]
assert jobintro.SHOW==2
for n,index,ends in [(5,2,True),(5,1,False),(40,2,True),(40,1,False),(2,2,True)]:
    e,m,l=cap(n,index,0x0003)
    assert e==ends,(n,index)
    assert (m,l)==((0xf,0x10003) if ends else (1,0x0003)),(n,index,hex(m),hex(l))
for k in range(jobintro.RUN):  # showings since the title: 0xf until the RUN-th, then the title
    e,m,l=cap(5,2,(k<<16)|5)
    assert e and ((m,l)==((0xf,((k+1)<<16)|5) if k+1<jobintro.RUN else (1,5))),(k,hex(m),hex(l))
# The input state no longer matters at the end (the game's own early-end test runs only while rows remain).
for inp in [(1,0),(3,8),(2,2),None]:
    e,m,l=cap(5,2,(2<<16)|4,inp)
    assert e and (m,l)==(0xf,(3<<16)|4),(inp,hex(m),hex(l))
# MAINSEQ null: no write, count reset
print('demo chain: one showing per run (index 2), next run on a new group until',jobintro.RUN,'then the title')
print('random title demo: shuffle, eligibility order, lock pairing, registers and cap passed')
# Story gating on the built table: run the game's row check (0x14ca7d0) on every row of the
# staged JobIntro.bin. For each progress mask, a group may show a new row only if a vanilla
# row of its gate set with the same unit, and one with the same class, could show then too.
import jobintro_table
from tables12 import IsFile
stage=work/_stagename
rel='romfs/GameData/JobIntro.bin'
# JI_JOBINTRO: check a table built outside a stage (a test copy) against the latest stage.
import os
_ji=Path(os.environ['JI_JOBINTRO']) if os.environ.get('JI_JOBINTRO') else stage/'Mods'/rel
_,new=jobintro_table.groups(IsFile(_ji.read_bytes()))
_,van=jobintro_table.groups(IsFile((stage/'before-jobintro'/rel).read_bytes()))
u,_=machine(state)
ROW=0x2350000
J=jobintro_table.SK(stage/'Mods/romfs/GameData/Job.bin')
def check(cond,mask):
    u.mem_write(ROW+0x10,struct.pack('<H',1)); u.mem_write(ROW+0x68,struct.pack('<H',cond))
    u.mem_write(SCENE+0xb8,struct.pack('<H',mask))
    u.reg_write(UC_ARM64_REG_X0,ROW); u.reg_write(UC_ARM64_REG_X1,SCENE+0xb8)
    u.reg_write(UC_ARM64_REG_X30,STOP); u.reg_write(UC_ARM64_REG_SP,0x2600000)
    u.emu_start(jobintro.ELIGIBLE,STOP,count=2000)
    return u.reg_read(UC_ARM64_REG_X0)&1
conds=sorted({r[7] for g in (new,van) for _,rows in g for _,r in rows[1:]})
FRESH,OWNER=jobintro_table.FRESH,0x2e  # no progress; the owner's live saves (1部/2部/共有_特殊 set, 3部 not)
masks=sorted({0,0x7ff,FRESH,OWNER}|{c for c in conds})
seen={(c,m):check(c,m) for c in conds for m in masks}
for (c,m),ok in seen.items():assert ok==eligible(c,m),(c,m)
# One pool for every group: a row's 条件 is its class's (the vanilla row with the fewest bits,
# or 8 for a class no vanilla row shows) joined with one of its unit's (8 for a unit no vanilla
# row shows), so a row shows only when both a vanilla row with that class and one with that
# unit could show.
ccond={};ucond={}
for _,rows in van:
    for _,r in rows[1:]:
        ucond.setdefault(r[0],set()).add(r[7]);c=ccond.get(r[1])
        if c is None or (bin(r[7]).count('1'),r[7])<(bin(c).count('1'),c):ccond[r[1]]=r[7]
for j in jobintro_table.ADDED:ccond[j]=8
for _,rows in new:
    assert rows[0][1][3:6]==rows[0][1][3:6]
    for _,r in rows[1:]:
        us=ucond.get(r[0],{jobintro_table.EXTRA})
        assert any(r[7]==ccond[r[1]]|u for u in us),(r[0],r[1],r[7])
added={r[0] for _,rows in new for _,r in rows[1:]}-set(ucond)
counts=[]
for m in masks:
    per=[[r for _,r in rows[1:] if seen[r[7],m]] for _,rows in new]
    cl={r[1] for g in per for r in g}
    counts.append((hex(m),len(cl),min(len(g) for g in per)))
    if m in (FRESH,OWNER):
        assert all(len(g)>=jobintro.CAP for g in per),(hex(m),[len(g) for g in per])
        import collections
        c=collections.Counter(r[1] for g in per for r in g)
        print('mask',hex(m),'classes',len(c),'rows per class min/max',min(c.values()),max(c.values()),
              'rank-1 share %.3f'%(sum(v for k,v in c.items() if J.get(k,3) in (0,1))/sum(c.values())),
              'added-unit share per row %.3f'%(sum(r[0] in added for g in per for r in g)/sum(len(g) for g in per)))
print('story gating: masks',len(masks),'(mask, classes seen, fewest rows in a group):',counts)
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
# Spells: every spell in the pool is a learnable attack spell with an AssetTable row, and every
# casting row's class has the W6 folder in its base set for the row's sex.
gd=stage/'Mods/romfs/GameData'
sp,left=jobintro_table.spells(gd)
import collections
cast=collections.defaultdict(collections.Counter)
for _,rows in new:
    for _,r in rows[1:]:
        if I.get(r[2],4) in (5,6):
            sx='女' if (P.get(r[0],32)==2 if jobintro.MARK not in r[6] else '女' in r[6]) else '男'
            assert r[2] in sp or r[2] in own[r[1]],(r[1],r[2])
            assert ok(r[1],sx,I.get(r[2],4)),(r[1],sx,r[2])
            cast[r[1]][r[2]]+=1
for jid in sorted(cast):
    for sx in '男女':
        if J.get(jid,4)==2 and sx=='男':continue
        assert ok(jid,sx,5) or ok(jid,sx,6),(jid,sx)
print('spells: pool',len(sp),sorted(k[4:] for k in sp),'left out',{k[4:]:v for k,v in left.items()})
print('spells cast per class:',{j[4:]:len(c) for j,c in sorted(cast.items())})
mag=[r for _,rows in new for _,r in rows[1:] if pick.magical(r[1]) and r[1]!='JID_バイヴ・カハ']
print('magical-class rows with Salamander/Zerberus: %.3f'%(sum(r[2] in jobintro_table.FISTS for r in mag)/len(mag)))
# Group choice (PICK at 0xa24428): a random group among those with a row the mask allows,
# never the one that played last when another is allowed.
TABLE=0x2390000;GVEC=0x23a0000;GRP=0x3000000;RW=0x3100000  # up to 64 groups (PICK's limit)
def tablemem(u,groups_conds):
    u.mem_write(0x21b0b88,struct.pack('<Q',TABLE));u.mem_write(TABLE,struct.pack('<Q',TABLE+0x100))
    gp=[GRP+0x1000*g for g in range(len(groups_conds))]
    u.mem_write(TABLE+0x140,struct.pack('<QQ',GVEC,GVEC+8*len(gp)));u.mem_write(GVEC,b''.join(struct.pack('<Q',g) for g in gp))
    for g,(ga,cs) in enumerate(zip(gp,groups_conds)):
        rows=[RW+0x10000*g+0x80*k for k in range(len(cs))]
        vec=ga+0x100
        u.mem_write(ga+0x28,struct.pack('<Q',ga+0x80));u.mem_write(ga+0x80,struct.pack('<QQ',vec,vec+8*len(rows)))
        u.mem_write(vec,b''.join(struct.pack('<Q',r) for r in rows))
        for k,(r,c) in enumerate(zip(rows,cs)):u.mem_write(r+0x10,struct.pack('<H',k));u.mem_write(r+0x68,struct.pack('<H',c))
def picks(groups_conds,mask,n,seed):
    st=(seed*2654435761&0xffffffff or 1,0x9abcdef0^seed,0x0fedcba9,0x87654321)
    u,calls=machine(st,0x1234+seed*7919)
    tablemem(u,groups_conds);u.mem_write(SCENE+0xb8,struct.pack('<H',mask))
    u.mem_write(jobintro.INDEX,struct.pack('<II',0,3<<16));out=[]  # a demo-chain count in LAST's upper half
    for k in range(n):
        u.reg_write(UC_ARM64_REG_X20,SCENE);u.reg_write(UC_ARM64_REG_X21,0x2279000);u.reg_write(UC_ARM64_REG_SP,0x2600000)
        for r in (19,22,23,24,26,27,28):u.reg_write(UC_ARM64_REG_X0+r,0x7000+r)
        u.emu_start(jobintro.PICK,jobintro.PICK+4,count=400000)
        assert u.reg_read(UC_ARM64_REG_PC)==jobintro.PICK+4 and u.reg_read(UC_ARM64_REG_SP)==0x2600000
        assert u.reg_read(UC_ARM64_REG_X21)==0x2279000 and all(u.reg_read(UC_ARM64_REG_X0+r)==0x7000+r for r in (19,22,23,24,26,27,28))
        g=u.reg_read(UC_ARM64_REG_X25)&0xffffffff
        idx,last=struct.unpack('<II',u.mem_read(jobintro.INDEX,8))
        out.append(g);assert idx==g and last==(3<<16)|(g+1),(idx,hex(last))
        # the scene end stores index+1 (wrapping), as 0xa2747c does
        u.mem_write(jobintro.INDEX,struct.pack('<I',(g+1)%len(groups_conds)))
    return out
newconds=[[0]+[r[7] for _,r in rows[1:]] for _,rows in new]
vanconds=[[0]+[r[7] for _,r in rows[1:]] for _,rows in van]
chis=[]
for name,layout in (('built table',newconds),('vanilla gating',vanconds)):
    for m in masks:
        el=[g for g,cs in enumerate(layout) if any(eligible(c,m) for c in cs[1:])]
        seq=[];runs=10 if m in (FRESH,OWNER,0x7ff,0xa) else 2
        for seed in range(runs):seq+=picks(layout,m,60,seed)
        assert set(seq)<=set(el) or not el,(name,hex(m))
        if len(el)>1:
            for seed_run in range(runs):
                run=seq[60*seed_run:60*seed_run+60];assert all(a!=b for a,b in zip(run,run[1:])),(name,hex(m),run)
            c=collections.Counter(seq);exp=len(seq)/len(el)
            # Every allowed group shows up in 600 picks (with 49 groups 120 picks may miss some).
            if runs==10:assert set(c)==set(el),(name,hex(m),c)
            # Evenness: chi-square against a uniform pick, below its 0.1% point (Wilson-Hilferty;
            # 29.8 for 10 degrees of freedom, as before the map groups).
            chi=sum((v-exp)**2/exp for v in c.values());k=len(el)-1
            crit=k*(1-2/(9*k)+3.09*(2/(9*k))**.5)**3
            if runs==10:assert chi<crit,(name,hex(m),c,chi,crit);chis.append(round(chi,1))
    print('group pick:',name,'masks',len(masks),'eligible groups at owner mask',[g for g,cs in enumerate(layout) if any(eligible(c,OWNER) for c in cs[1:])],
          'first picks',picks(layout,OWNER,8,11),picks(layout,OWNER,8,12))
print('group pick chi-square (4 masks x 2 layouts, 600 picks each):',chis)
print('group pick: random, gated groups never, no back-to-back repeat when another group is allowed: passed')
# Look rows keyed on an unset join variable (Orpheus's data form) never apply in the demo:
# every row of such a unit carries its 加入_ key.
J_=jobintro_table.joins(stage/'Mods/romfs/GameData')
nj=0
for _,rows in new:
    for _,r in rows[1:]:
        for k in J_.get(r[0],[]):assert k in r[6],(r[0],r[6]);nj+=1
print('join keys: units',J_,'rows carrying one',nj)
# Where each row stands (2026-12-22, the bow on SC12_09): the demo puts the unit at the row's
# 中心X/中心Z (row +0x80/+0x81, read at 0xa2579c). Every row stands on the centre its kind
# (bow, magic, melee) has in the group's vanilla rows (the most used one), or the first vanilla
# row's centre when the kind has none; bows on maps whose vanilla rows show none use
# jobintro_table.BOWSPOT (checked in game), and every group can show bows.
I_=jobintro_table.SK(stage/'Mods/romfs/GameData/Item.bin')
def kind_(iid):
    t=I_.get(iid,4);return 'bow' if t==3 else 'magic' if t in (5,6) or iid in jobintro_table.FISTS else 'melee'
# Map groups (2026-12-22, every battle map): after the vanilla groups, one group per map
# jobintro_maps.maps picks, in that order; every row of such a group stands on the map's cell.
import jobintro_maps
mg=new[len(van):]
used={vr[0][1][8] for _,vr in van}
picked,nospot=jobintro_maps.maps(stage/'Mods/romfs/GameData',used)
assert [rows[0][1][8] for _,rows in mg]==[q[0] for q in picked],([rows[0][1][8] for _,rows in mg],picked)
assert len(new)<=64
for (_,rows),q in zip(mg,picked):
    assert rows[0][1][:8]==van[0][1][0][1][:8] and rows[0][1][9:]==[0,0]
    assert len(rows)>1 and all((r[9],r[10])==q[3] for _,r in rows[1:]),(q,rows[1][1])
# The crash of 2026-12-22 (0x142f700 splitting an empty name, from 0xa27a40): a test copy with
# only Tr034E_1, Tr044E_1 and SC11_13 crashed in 35 s. Every map group's BattleField row must
# name what the vanilla demo maps name.
from tables12 import sheet,values
_bf=IsFile((stage/'Mods/romfs/GameData/BattleField.bin').read_bytes());_,_t=sheet(_bf,0);_N=[q[0] for q in _t['fields']]
_R={}
for _,r in values(_bf,0):_R.setdefault(r[_N.index('配置名')],r)
for _,rows in mg:
    r=_R[rows[0][1][8]]
    for k in ('派生フィールド','sound_Dispos_ID','進撃BGM','戦闘BGM','スクリプト名','タイトル名'):assert r[_N.index(k)] not in ('None',''),(rows[0][1][8],k)
assert not {'Tr034E_1','Tr044E_1','SC11_13'}&{rows[0][1][8] for _,rows in mg}
print('map groups:',len(mg),'new maps,',len(new),'groups; no cell found:',nospot)
print('map cells:',[(q[0],q[3],'tier',q[5]) for q in picked])
nb=[]
for g,((_,rows),(_,vrows)) in enumerate(zip(new,van)):
    sp={}
    for _,r in vrows[1:]:sp.setdefault(kind_(r[2]),[]).append((r[9],r[10]))
    mp=vrows[0][1][8];fx=jobintro_maps.fixed
    sp={k:fx(mp,max(sorted(set(v)),key=v.count)) for k,v in sp.items()};first=fx(mp,(vrows[1][1][9],vrows[1][1][10]))
    if 'bow' not in sp:sp['bow']=fx(mp,jobintro_table.BOWSPOT[vrows[0][1][8]])
    for _,r in rows[1:]:
        k=kind_(r[2]);assert k!='bow' or 'bow' in sp,(g,r);assert (r[9],r[10])==sp.get(k,first),(g,r,sp)
    nb.append((g,vrows[0][1][8],sum(kind_(r[2])=='bow' for _,r in rows[1:]),sp))
assert all(n>0 for _,_,n,_ in nb),nb
print('row centres: bows in every group; centres by kind:',nb)
# Units under the ground (owner, 2026-12-23): no row may stand where the map's height grid has a
# step over 0.30 m within 2 m of either unit's corner (demo_ground.flat, offline map collision from
# the game dump; skipped without it). Unknown cells (no offline grid hit: the map's .mapl pieces carry
# their own collision) are listed; in the in-game scan of 2026-12-23 their units looked grounded at
# overview size (not checked close up). Maps in jobintro_maps.DROP (no ground drawn in the demo) never show.
import demo_ground,jobintro_maps
assert not {rows[0][1][8] for _,rows in new}&jobintro_maps.DROP,'a dropped map is in the table'
if demo_ground.MAPROOT.is_dir():
    _bfr={r[_N.index('配置名')]:r for _,r in values(_bf,0)}
    bad=[];unk=set();nc=0
    for _,rows in new:
        mp=rows[0][1][8];r=_bfr.get(mp)
        if r is None:unk.add((mp,'no BattleField row'));continue
        G=demo_ground.ground(r[_N.index('フィールド名')],r[_N.index('派生フィールド')],mp)
        for c in sorted({(rr[1][9],rr[1][10]) for rr in rows[1:]}):
            ok,why=demo_ground.flat(G,*c);nc+=1
            if ok is False:bad.append((mp,c,why))
            elif ok is None:unk.add((mp,c))
    assert not bad,bad
    print('stand cells: %d checked flat, unknown offline: %s'%(nc-len(unk),sorted(unk)))
else:print('stand cells: game dump missing, flat check skipped')
# Weapon models (2026-12-22, the horse-shaped bow): every item a row carries resolves through its
# asset flag (Item field 78) to AssetTable rows; no row whose key sets hold that flag may set a
# body, head, hair or mount model (a key collision would put such a model in the hand), and the
# hand models it sets (右手, 左手) must come from the weapon folders (W*). IID_馬殺しの弓 passes:
# its W4_008_Bw is the game's own bow, whose two limbs are rearing horses (same geometry in the
# game's file and the mod's).
import ast as _ast
_a=IsFile((stage/'Mods/romfs/GameData/AssetTable.bin').read_bytes())
_,_t=jobintro_table.sheet(_a,0);_nm=[q[0] for q in _t['fields']]
_NOT={'体モデル','体格','頭モデル','髪モデル','馬モデル','馬衣装1','馬衣装2'}
_rows=[(_ast.literal_eval(r[0]),r) for _,r in jobintro_table.values(_a,0) if r[0]!='None']
bad=[];seen=set();nrow=0
for _,rows in new:
    for _,r in rows[1:]:
        iid=r[2]
        if not iid or iid in seen:continue
        seen.add(iid);aid=I_.get(iid,78)
        if not aid:continue
        for alts,rr in _rows:
            if not any(aid in alt for alt in alts):continue
            nrow+=1
            for j in range(1,len(rr)):
                if rr[j] in ('None','','[]','null','0','0.0'):continue
                if _nm[j] in _NOT:bad.append((iid,_nm[j],rr[j]))
                elif _nm[j] in ('右手','左手') and not rr[j].startswith('W'):bad.append((iid,_nm[j],rr[j]))
assert not bad,bad
print('weapon models: %d items, %d AssetTable rows on their asset flags, no body/head/mount model, hands from W*'%(len(seen),nrow))
# Ground (2026-12-23): the stand cell's height is read after the cell is filled when the game left it empty.
# Run the game's placement reads (player 0xa2579c..0xa257f4, enemy 0xa25c14..0xa25c70) with the patch: the fill
# 0x7c88b0 is stubbed to write a known record; it must be called with (S, cx, cz) only for an all-zero record of a
# grid cell while no grid jobs are pending, and every register but the ones the game's own code sets must survive.
assert all(a in patch for a in jobintro.GROUND)
SG=0x3100000; ROWG=0x3200000
def ground(start,end,cx,cz,rec,cnt=0,null=False):
    u,_=machine(state); u.reg_write(UC_ARM64_REG_CPACR_EL1,0x300000)  # FP/SIMD on
    slot=0x3300000; u.mem_write(0x21b0bf0,struct.pack('<Q',slot)); u.mem_write(slot,struct.pack('<Q',0 if null else SG))
    G=SG+0xa008; u.mem_write(SG+0xf018,struct.pack('<Q',G)); u.mem_write(SG+0xf0b8,struct.pack('<i',cnt))
    i=cx+32*cz; i=i if i<0x400 else 0
    u.mem_write(G+i*0x14,struct.pack('<5f',*rec) if rec else bytes(0x14))
    u.mem_write(ROWG+0x80,bytes([cx,cz]))
    fills=[]
    def hook(u,pc,size,_):
        if pc==jobintro.FILL:
            a=(u.reg_read(UC_ARM64_REG_X0),u.reg_read(UC_ARM64_REG_X1)&0xffffffff,u.reg_read(UC_ARM64_REG_X2)&0xffffffff)
            fills.append(a); x,z=a[1],a[2]
            u.mem_write(G+(x+32*z)*0x14,struct.pack('<5f',2.91,2.95,2.97,3.0,3.1))
            for r in range(0,19):u.reg_write(UC_ARM64_REG_X0+r,0xbad00000+r)
            for r in range(0,8):u.reg_write(UC_ARM64_REG_Q0+r,0xbad0+r)
            for r in range(16,32):u.reg_write(UC_ARM64_REG_Q0+r,0xbad0+r)
            u.reg_write(UC_ARM64_REG_PC,u.reg_read(UC_ARM64_REG_LR))
    u.hook_add(UC_HOOK_CODE,hook)
    keep={r:0x7000+r for r in list(range(0,8))+list(range(12,19))+list(range(20,29))}
    for r,v in keep.items():u.reg_write(UC_ARM64_REG_X0+r,v)
    u.reg_write(UC_ARM64_REG_X19,ROWG); u.reg_write(UC_ARM64_REG_SP,0x2600000)
    qs={r:(0x1111222233334444<<64|r) for r in list(range(4,8))+list(range(8,32))}
    for r,v in qs.items():u.reg_write(UC_ARM64_REG_Q0+r,v)
    u.reg_write(UC_ARM64_REG_Q1,0x40200000); u.reg_write(UC_ARM64_REG_Q2,0x40a00000)  # s1 2.5, s2 5.0 as the game sets them
    u.emu_start(start,end,count=5000)
    assert u.reg_read(UC_ARM64_REG_PC)==end and u.reg_read(UC_ARM64_REG_SP)==0x2600000
    assert all(u.reg_read(UC_ARM64_REG_X0+r)==v for r,v in keep.items()),'registers'
    assert all(u.reg_read(UC_ARM64_REG_Q0+r)==v for r,v in qs.items()),'vector registers'
    assert u.reg_read(UC_ARM64_REG_X19)==ROWG
    s3=struct.unpack('<f',struct.pack('<I',u.reg_read(UC_ARM64_REG_Q3)&0xffffffff))[0]
    return fills,s3
PL=(0xa2579c,0xa257f4); EN=(0xa25c14,0xa25c70)  # both paths (singleton or not) meet here
for (st,en),k in ((PL,0),(EN,2)):
    f,y=ground(st,en,29,9,None); assert f==[(SG,29,9)] and abs(y-[2.91,2.95,2.97][k])<1e-6,(f,y)
    f,y=ground(st,en,14,5,[-0.0]*5); assert f==[] and y==0,(f,y)            # filled (-0 is a height)
    f,y=ground(st,en,14,5,[1.5,1.6,1.7,1.8,1.9]); assert f==[] and abs(y-[1.5,1.6,1.7][k])<1e-6
    f,y=ground(st,en,29,9,[-100.0]*5); assert f==[] and y==-100             # no hit stays as the game left it
    f,y=ground(st,en,29,9,None,cnt=1); assert f==[] and y==0                # grid jobs pending: no fill
    f,y=ground(st,en,40,3,None); assert f==[] and y==0                      # off the grid: no fill
    f,y=ground(st,en,29,9,None,null=True); assert f==[] and y==0            # no singleton: the game's 0
print('demo ground: empty stand cell filled with (S,cx,cz) before the read, player and enemy; filled, missed, pending,'
      ' off-grid and null cases untouched; registers kept')
