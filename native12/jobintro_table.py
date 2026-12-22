"""Build the random title demo table (JobIntro.bin) for jobintro.py.

Each JobIntro group keeps row 0 (map, camera and the group's route/part/chapter
gate) unchanged. Its cast rows are replaced by a pool of unit, class, weapon and
outfit combinations; jobintro.py shuffles the pool each time the group plays and
shows the first CAP rows the save may see.

Gating. Groups that share a row-0 gate share one pool source: the units and the
classes of their vanilla cast rows, each with its own 条件 bits. A new row's 条件
is the union of its unit's and its class's bits, so it needs everything both
vanilla rows needed (the game checks each bit on its own: 2 Part 1 cleared,
4 Part 2 cleared, 8 first reached Part 3 section 2, 16 Part 3 cleared).
Playable units the vanilla demo never shows, including the mod's added units,
join only the pool of the latest gate (the one holding the divine classes) and
also need EXTRA, so a save sees them only after reaching Part 3 section 2.

Legality. A unit takes only classes in its Person class list (field 8, the
classes it may change into), and a class whose Job 性別 is 2 only female units
(Person 性別 2). Each class keeps a weapon and any mount flag that a vanilla
row used with it.

Outfits. Every row carries デフォルト衣装, which selects the unit's own body in
the AssetTable instead of the class outfit. Where the unit has a Part 3 look
(an AssetTable alternative with its AID and FWT3) FWT3 is added at random, and
where its body differs with FWALT (the special outfit) FWALT is added at random.
In game (2026-12-21 flag test) デフォルト衣装 gave the unit's own look and FWT3 its
Part 3 look; FWALT without デフォルト衣装 gave the class look.
Units without a personal body row for デフォルト衣装 are left out. A unit's AID is its
Person field 137 (Lindo's is AID_リンド). The avatar (Person 性別 3, Ishmal) has
AssetTable rows keyed by sex, body and head, but in game (2026-12-22) the demo used
the save's own avatar for all of them: rows given 女 keys still showed the save's
male, hooded Ishmal. So Ishmal rows carry no such keys and get no female-only class.
"""
from tables12 import *
from dump import cell
import ast,random
SEED=20261221
PER_UNIT=2
EXTRA=8
CAP=7

def groups(f):
    s=Schema(f); g,=s.inst; typ=s.types[g['type']]
    out=[]
    for n in range(g['count']):
        h=g['rows']+48*n; cnt,=struct.unpack_from('<H',f.data,h+18); st=f.target(h+32)[1]
        rows=[(st+typ['rs']*j,[cell(f,st+typ['rs']*j,x) for x in typ['fields']]) for j in range(cnt)]
        out.append((h,rows))
    return typ,out

def looks(gd):
    a=IsFile((gd/'AssetTable.bin').read_bytes())
    _,t=sheet(a,0)
    names=[q[0] for q in t['fields']]
    body=names.index('体模型') if '体模型' in names else names.index('体モデル')
    rows=[(ast.literal_eval(r[0]) if r[0]!='None' else [],r[body]) for _,r in values(a,0)]
    def personal(aid,keys):
        hit=None
        for alts,b in rows:
            if b in ('None',''):continue
            for alt in alts:
                pos={k for k in alt if not k.startswith('!')}
                neg={k[1:] for k in alt if k.startswith('!')}
                if aid in pos and pos<=keys and not neg&keys:hit=b
        return hit
    def tagged(aid,tag):
        return any(aid in alt and tag in alt for alts,_ in rows for alt in alts)
    return personal,tagged

def build(raw,gd,only=None):
    """only: a test table where every group shows just these units, ungated."""
    f=IsFile(raw)
    typ,gs=groups(f)
    fields={name:off for name,_,_,off in typ['fields']}
    P=SK(gd/'Person.bin'); J=SK(gd/'Job.bin')
    roster=[k for k in P.rows if P.get(k,3)&1]
    personal,tagged=looks(gd)
    variants={}
    left=[]
    for pid in roster:
        aid=P.get(pid,137) or 'AID_'+pid[4:]
        # Person 性別 3 is the player's avatar: its looks are keyed by sex, body and head.
        avatar=P.get(pid,32)==3
        own={aid,'デフォルト衣装'}|({'男','身体A','頭部A'} if avatar else set())
        if not personal(aid,own):
            left.append(pid);continue
        alt=any(personal(aid,own|{'FWALT'}|t)!=personal(aid,own|t) for t in (set(),{'FWT3'}))
        variants[pid]=(tagged(aid,'FWT3'),alt,avatar)
    gate=lambda rows:tuple(rows[0][1][3:6])
    sets={}
    for h,rows in gs:
        units,classes=sets.setdefault(gate(rows),({},set()))
        for _,r in rows[1:]:
            units.setdefault(r[0],set()).add(r[7])
            classes.add((r[1],r[2],tuple(r[6]),r[7]))
    shown={p for units,_ in sets.values() for p in units}
    latest=max(sets,key=lambda k:max(c for *_,c in sets[k][1]))
    extra=[p for p in roster if p not in shown and p in variants]
    for p in extra:sets[latest][0][p]={EXTRA}
    if only:
        for k in sets:sets[k]=({p:{0} for p in only},{(j,i,m,0) for j,i,m,c in sets[k][1]})
    rng=random.Random(SEED)
    serial=max(struct.unpack_from('<H',f.data,a+0x16)[0] for h,rows in gs for a in [h]+[a for a,_ in rows])
    report=[];skipped={}
    for n,(h,rows) in enumerate(gs):
        units,classes=sets[gate(rows)]
        classes=sorted(classes)
        new=[]
        for pid in sorted(units):
            if pid not in variants:continue
            allowed=set(P.get(pid,8) or ())
            late,alt,avatar=variants[pid]
            for cu in sorted(units[pid]):
                for _ in range(PER_UNIT*(4 if only else 1)):
                    keys=[]
                    sex=P.get(pid,32)  # 3 for the avatar: the save decides, so no female-only class
                    legal=[c for c in classes if c[0] in allowed and (J.get(c[0],4)!=2 or sex==2)]
                    if not legal:skipped.setdefault(pid,set()).add(n);continue
                    jid,iid,mount,cc=rng.choice(legal)
                    flags=list(mount)+['デフォルト衣装']+keys+(['FWALT'] if alt and rng.random()<.5 else [])+(['FWT3'] if late and rng.random()<.5 else [])
                    new.append((pid,jid,iid,flags,cu|cc))
        rng.shuffle(new)
        rs=typ['rs']
        at=f.append(bytes(rs*(1+len(new))))
        head,template=rows[0][0],rows[1][0]
        f.data[at:at+rs]=f.data[head:head+rs]
        for slot in [s for s in f.ptr if head<=s<head+rs]:f.set_ptr(at+slot-head,f.target(slot))
        for j,(pid,jid,iid,flags,cond) in enumerate(new,1):
            a=at+rs*j
            f.data[a:a+rs]=f.data[template:template+rs]
            for slot in [s for s in f.ptr if template<=s<template+rs]:
                if slot-template in (8,):f.set_ptr(a+8,f.target(slot))
            serial+=1
            struct.pack_into('<H',f.data,a+0x10,j);struct.pack_into('<H',f.data,a+0x16,serial)
            for name,text in (('キャラ',pid),('兵種',jid),('武器',iid)):f.set_ptr(a+fields[name],('s',text))
            k=a+fields['アセットフラグ']
            struct.pack_into('<HH',f.data,k,0,8);f.set_ptr(k+8,None)
            if flags:
                arr=f.append(bytes(8*len(flags)))
                for q,t in enumerate(flags):f.set_ptr(arr+8*q,('s',t))
                f.set_ptr(k+8,('d',arr));struct.pack_into('<H',f.data,k,len(flags))
            struct.pack_into('<H',f.data,a+fields['条件'],cond)
            f.set_ptr(a+fields['戦場'],None)
        f.set_ptr(h+32,('d',at));struct.pack_into('<H',f.data,h+18,1+len(new))
        report.append((n,gate(rows),len(new)))
    out=f.encode()
    # Read it back: every group keeps row 0 and holds exactly the planned rows.
    t2,back=groups(IsFile(out))
    assert len(back)==len(gs)
    for (h,rows),(h2,rows2),(n,g,count) in zip(gs,back,report):
        assert rows2[0][1]==rows[0][1] and len(rows2)==1+count
        for _,r in rows2[1:]:
            assert r[0] in variants and 'デフォルト衣装' in r[6] and r[8] is None
            assert only or r[0] in sets[gate(rows)][0]
            assert 'FWALT' not in r[6] or variants[r[0]][1]
            assert J.get(r[1],4)!=2 or P.get(r[0],32)==2
            assert not {'男','女'}&set(r[6])
            assert r[1] in P.get(r[0],8)
    return out,{'groups':report,'extra':extra,'left':left,'latest':latest,'variants':variants,'skipped':skipped}

def expand(dest,ledger):
    """Stage step: replace the staged JobIntro.bin and its ledger row."""
    rel='romfs/GameData/JobIntro.bin'
    p=dest/'Mods'/rel
    raw=p.read_bytes()
    [i]=[i for i,r in enumerate(ledger) if tuple(r[:2])==('Mods',rel)]
    row=ledger[i]
    assert sha(raw)==row[-1]
    backup=dest/'before-jobintro'/rel
    backup.parent.mkdir(exist_ok=True,parents=True)
    if not backup.exists():backup.write_bytes(raw)
    out,info=build(raw,dest/'Mods/romfs/GameData')
    p.write_bytes(out)
    ledger[i]=(*row[:2],row[2]+'; random title demo',*row[3:-1],sha(out))
    print('random title demo',info['groups'],'extra',len(info['extra']),'left',info['left'],flush=True)
    return info

if __name__=='__main__':
    stage=work/(work/'latest.txt').read_text().strip()
    gd=stage/'Mods/romfs/GameData'
    src=stage/'before-jobintro/romfs/GameData/JobIntro.bin'
    out,info=build((src if src.exists() else gd/'JobIntro.bin').read_bytes(),gd)
    print('groups',info['groups']);print('latest gate',info['latest'],'extra units',len(info['extra']),info['extra'])
    print('left out (no personal body for デフォルト衣装)',info['left']);print('no legal class in some groups',info['skipped']);print('bytes',len(out))
