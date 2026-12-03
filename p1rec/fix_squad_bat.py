# 2026-11-27: battalion ids -> the game's own (fnv1_64 of the LID name), Long gets Aegina Monks,
# squad flags / unit numbers / mount owners removed from clear-data copies, squad flags removed from armies
# of saves that have no squads.
import sys,struct,os,shutil
exec(open('/tmp/lh.py').read())
SRC='/home/claude/out175/000/'; BAK='/home/claude/p1rec/savebak_squadbat/'; ORIG='/home/claude/in143/save/000/'
KEEP_ARMY={'Auto','Chapter_Ism_0_2','Chapter_Ism_0_3','Route_Ism'}; FROM_ORIG={'Chapter_Ism_3_3'}
LONG_ROW=89
def entries(f,at):
    p=f.payload; end=f.ptr(at); n=struct.unpack_from('<H',p,at+5)[0]; i=at+7; k=0; out=[]
    while k<n and i<end:
        if p[i]==0: i+=1; k+=1; continue
        out.append(i); i+=17; k+=1
    return out
def squad_at(q, st, end):
    for j in range(end - 11, max(st,end-300), -1):
        if q[j] == 4 and q[j + 1] == 0 and q[j + 2] == 5 and q[j + 3] <= 16:
            s = j + 4 + 8 * q[j + 3]
            if 7 <= end - s <= 10 and not any(q[s + 7:end]): return s
    return None
def ride_at(q,u):
    t=tail2(q,u.start,u.end); a=legslot(q,u); at=a if a is not None else t-11
    i=at-18
    while i>u.start and i>at-400:
        if q[i]==6 and q[i-1]==35:
            r,nxt=core.Ride.read(q,i,at)
            if r is not None and nxt==at: return i
        i-=1
    return None
def run(fn):
    raw=open(SRC+fn,'rb').read()
    if not os.path.exists(BAK+fn): shutil.copy(SRC+fn,BAK+fn)
    q=bytearray(core.unpack(raw)); f=core.SaveFile(q); T=core.SaveTree.read(q); log={}
    def bump(k,n=1): log[k]=log.get(k,0)+n
    # 1. ids
    for nm,st in (('pool',core.party_store(f)),('catalog',core.reliquary_store(f))):
        if not st: continue
        for o in entries(f,st[2]):
            r=q[o+1]
            if struct.unpack_from('<Q',q,o+9)[0]!=H[r]: struct.pack_into('<Q',q,o+9,H[r]); bump(nm+' ids')
    for st in T._u_starts:
        u=f.unit_at(st); a=legslot(q,u)
        if a is not None and struct.unpack_from('<Q',q,a+9)[0]!=H[q[a+1]]: struct.pack_into('<Q',q,a+9,H[q[a+1]]); bump('unit ids')
    # 2. clear-data copies
    rl=route_lists(q); L=rl[4] if rl else []
    for l in L:
        for u in l:
            if q[u.start+8]&0x18: q[u.start+8]&=0xE7; bump('roster flags')
            t=tail2(q,u.start,u.end)
            if q[t-9]: q[t-9]=0; bump('roster numbers')
            a=legslot(q,u)
            if a is not None and q[a+2]: q[a+2]=0; bump('roster battalion owners')
            ra=ride_at(q,u)
            if ra is not None and q[ra+9]: q[ra+9]=0; bump('roster mount owners')
            s=squad_at(q,u.start,u.end)
            if s is not None and bytes(q[s:s+7])!=b'\x00\x00\x00\x00\x00\xff\xff': q[s:s+7]=b'\x00\x00\x00\x00\x00\xff\xff'; bump('roster tags')
    # 3. army squad flags
    if fn not in KEEP_ARMY:
        keep={}
        if fn in FROM_ORIG:
            q0=bytearray(core.unpack(open(ORIG+fn,'rb').read())); f0=core.SaveFile(q0); T0=core.SaveTree.read(q0)
            keep={u.person:q0[u.start+8]&0x18 for u in pool_units(f0,T0)}
        for u in pool_units(f,T):
            w=(q[u.start+8]&0xE7)|keep.get(u.person,0)
            if w!=q[u.start+8]: q[u.start+8]=w; bump('army flags')
    # 4. battalions that need a record added
    f=core.SaveFile(q); T=core.SaveTree.read(q)
    army={A.nm(u.person):u for u in pool_units(f,T)}
    if 'Long' in army:
        u=army['Long']; g=core.gear(f,u)
        if g and not g.legion:
            num=g.unit_number; ps=core.party_store(f)
            sp=next((o for o in entries(f,ps[2]) if q[o+1]==LONG_ROW and q[o+2]==0),None)
            if sp is not None: q[sp+2]=num
            else:
                PL=core.legions(f,ps[2]); PL.append(core.Legion(LONG_ROW,num,H[LONG_ROW])); q=bytearray(core.with_legions(f,ps[2],PL)); bump('pool entries added')
            f=core.SaveFile(q); T=core.SaveTree.read(q); u=next(x for x in pool_units(f,T) if A.nm(x.person)=='Long'); g=core.gear(f,u)
            q=bytearray(core.with_gear(f,u,g,g.ride,core.Legion(LONG_ROW,num,H[LONG_ROW]))); bump('Long army')
    # roster copies without a battalion whose army copy has one (and Long)
    while True:
        f=core.SaveFile(q); T=core.SaveTree.read(q); rl=route_lists(q); L=rl[4] if rl else []
        army={A.nm(u.person):u for u in pool_units(f,T)}; done=True
        for l in L:
            for u in l:
                n=A.nm(u.person); g=core.gear(f,u)
                if not g or g.legion or g.ride or n not in army: continue
                a=legslot(q,army[n])
                if a is None: continue
                row=q[a+1]
                q=bytearray(core.with_gear(f,u,g,None,core.Legion(row,0,H[row]))); bump('roster battalions added'); log.setdefault('who',[]).append(n); done=False; break
            if not done: break
        if done: break
    # catalog must know every row in use (saves that have a catalog)
    f=core.SaveFile(q); rs=core.reliquary_store(f)
    if rs:
        R=core.legions(f,rs[2]); have={l.row for l in R}; T=core.SaveTree.read(q); need=set()
        for st in T._u_starts:
            a=legslot(q,f.unit_at(st))
            if a is not None: need.add(q[a+1])
        need|={l.row for l in core.legions(f,core.party_store(f)[2])}
        add=sorted(r for r in need-have if r>=31)
        if add and R:
            R+= [core.Legion(r,0,H[r]) for r in add]; q=bytearray(core.with_legions(f,rs[2],R)); log['catalog rows added']=add
    f=core.SaveFile(q); core.SaveTree.read(q); f.units()
    out=core.pack(raw,q); open(SRC+fn,'wb').write(out)
    print('%-17s hash %s %s'%(fn,core.hashes_match(out),log),flush=True)
for fn in sys.argv[1:]: run(fn)
