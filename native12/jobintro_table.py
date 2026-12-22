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
male, hooded Ishmal. jobintro.py now makes the demo take the avatar's look from the
row: each Ishmal row carries jobintro.MARK, a random sex, 身体, 頭部, 肌色 and 髪色,
hood on or off (AID_イシュマールフード / AID_フード無し) and sometimes マント無し.
The avatar never gets a female-only class (see build).
"""
from tables12 import *
from dump import cell
import ast,random
import jobintro
SEED=20261221
# Playable classes no vanilla demo row shows. Each gets a weapon its Job can use
# whose animation set exists (romfs Animation/AB: 374xA W1, 398xA W6, 394xC W2,
# 999FE W2), joins the latest gate like the other rank-4 classes, and needs 条件 8.
# バイヴ・カハ casts black magic (Job 黒魔 3; トロン is 種類 5, black magic; 999FE has W6).
ADDED={'JID_トリックスター':'IID_銀の剣','JID_覚者':'IID_トロン','JID_セーレ':'IID_銀の槍','JID_バイヴ・カハ':'IID_トロン'}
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

def mounts(gd):
    """Random mounts. Job.bin sheet 2 (乗り物) gives each RID a 種類; a class's own
    乗り物 RID gives the 種類 it rides. An RID is offered when an AssetTable row sets
    馬モデル for it from the RID alone or with one 柄 (coat) key; those 柄 keys are
    offered with it. Classes whose own 馬モデル is not a BD_ animal (戦車兵's chariot,
    戦象兵's elephant) keep it. Returns {jid: {rid: [柄 or None]}}."""
    jf=IsFile((gd/'Job.bin').read_bytes())
    kind={k:r[0] for k,r in values(jf,2)}
    a=IsFile((gd/'AssetTable.bin').read_bytes())
    _,t=sheet(a,0)
    names=[q[0] for q in t['fields']]
    horse=names.index('馬モデル')
    coats={};classmodel={}
    for _,r in values(a,0):
        if r[0]=='None' or r[horse] in ('None','','null'):continue
        for alt in ast.literal_eval(r[0]):
            pos=[k for k in alt if not k.startswith('!')]
            rids=[k for k in pos if k.startswith('RID_')]
            rest=[k for k in pos if not k.startswith('RID_')]
            if len(rids)==1 and len(rest)<=1 and all(k.startswith('柄') for k in rest):
                coats.setdefault(rids[0],set()).add(rest[0] if rest else None)
            if not rids and len(pos)==2 and pos[0].startswith('JID_') and pos[1] in ('男','女'):
                classmodel.setdefault(pos[0],r[horse])
    J=SK(gd/'Job.bin')
    out={}
    for jid in J.rows:
        own=J.get(jid,11)
        if not own or not classmodel.get(jid,'').startswith('BD_'):continue
        out[jid]={rid:sorted(cs,key=lambda c:c or '') for rid,cs in sorted(coats.items()) if kind.get(rid)==kind[own]}
    return out

# Item 種類 -> the W<n> animation folder that plays it. 0-5 are 剣 槍 斧 弓 格闘 黒魔 (W1-W6,
# e.g. the 弓 row's AB_799MA_W4). 白魔 (6) has no folder of its own anywhere (no W7 in romfs),
# and vanilla rows give ビショップ/ワイズマン/プリースト 白魔 tomes, so it plays W6 too.
WFOLDER={0:1,1:2,2:3,3:4,4:5,5:6,6:6}
BLACK=5

# Job 移動タイプ -> the AssetTable key that picks a rider/armour base animation set (rows 11-20).
# 飛行 (8) and 戦象 (10) classes name their base set in their own class row.
MOVEKEY={3:'重装移動',5:'騎馬移動',6:'重騎移動',7:'跳躍移動',9:'戦車移動',11:'森騎移動'}
# Tomes: the ones vanilla title-demo rows give a class (all tomes have 値段 0 and 価値 0, so
# shop price and tier cannot tell player spells from enemy or unique ones).
# Magic gauntlets (格闘, 魔法攻撃効果, range 1-2): 価値 5 with no price, so the weapon rule would
# leave them out; the owner wants them (2026-12-22). They carry their own critical, W16MA/FA_W5
# SpecialMC, with 995MA/FA_W5 AttackM1/AttackMC, so a class's own-critical rule does not limit them.
FISTS=('IID_サラマンダー','IID_ツェルベロス')
TOMES=('IID_ファイアー','IID_サンダー','IID_ボルガノン','IID_シェイバー','IID_アイスブレード','IID_トロン',
       'IID_アロー','IID_ドーラ△','IID_硝子の車輪','IID_リザイア','IID_エンジェル','IID_オーラ')

# Job ランク -> weapon 価値 tier (1 bronze/wood, 2 iron, 4 silver), as vanilla demo rows give them.
TIER={0:1,1:1,2:1,3:2,4:4,5:4}

def arms(gd):
    """Random weapons. Returns pick(aid, sex, jid, tier, rng) -> IID or None, and helpers.
    Types: a class can use a 種類 when its Job weapon level (fields 78-84) is above 0.
    Weapons (種類 0-4): 用途 1, on sale (値段 > 0), not unique (価値 1-4), no ＋ refinements or
    map copies (no _ in the name), range within 1-3; 価値 is the class's rank tier (TIER) or
    one below; the class's vanilla item is always a choice too. Tomes (5 黒魔, 6 白魔): TOMES only.
    Animations: AssetTable gives each unit a base set (a row with AB_<set>_W0: by sex, by the
    movement key, or the class's own row; the last match wins) and class or unit sets on top.
    The base set must have the folder W<n> for the item's 種類 (WFOLDER), in the mod's romfs or
    the game's. Class and unit sets may lack it: vanilla rows play items their class set has
    no folder for (358MC トルバドール has no W6 and its row casts サンダー; 404FE 聖天翼兵 has no
    W2 and its row uses 銀の槍)."""
    from common import old
    roots=[gd.parent/'Animation/AB',old/'romfs/Animation/AB']
    def has(st,w):return any((r/st/('W%d'%w)).is_dir() for r in roots)
    I=SK(gd/'Item.bin');J=SK(gd/'Job.bin')
    a=IsFile((gd/'AssetTable.bin').read_bytes())
    _,tb=sheet(a,0);names=[q[0] for q in tb['fields']];an=names.index('アニメ')
    items={}
    for k in I.rows:
        t=I.get(k,4)
        if k in FISTS:
            items.setdefault(t,[]).append((k,None));continue
        if t in (5,6):
            if k in TOMES:items.setdefault(t,[]).append((k,None))
            continue
        if t not in WFOLDER or I.get(k,5)!=1 or not I.get(k,7) or I.get(k,9) not in (1,2,3,4):continue
        if '＋' in k or '_' in k[4:] or not 1<=I.get(k,17)<=I.get(k,18)<=3:continue
        # No thrown axes: AssetTable gives hand axes (key 短斧) the sets AB_W05.., which have no
        # folder in the game's or the mod's romfs. The 短斧 key is not in Item.bin; it is taken
        # here to mean the axes that reach 2 (inferred from the name 短斧, not from the code).
        items.setdefault(t,[]).append((k,I.get(k,9)))
    import os
    # Classes with their own critical clip: the class's own animation sets (its JID row's AB_<set>_W#,
    # not the shared 998/999 sets) that hold AttackC, AttackSC or AttackMC, by W folder.
    own={}
    for _,r in values(a,0):
        if r[0]=='None' or r[an] in ('None','[]',''):continue
        for alt in ast.literal_eval(r[0]):
            pos=[k for k in alt if not k.startswith('!')]
            if len(pos)==2 and pos[0].startswith('JID_') and pos[1] in ('男','女'):
                for x in ast.literal_eval(r[an]):
                    if not x.endswith('_W#') or x[3:6] in ('998','999'):continue
                    for q in roots:
                        d=q/x[3:-3]
                        if not d.is_dir():continue
                        for w in os.listdir(d):
                            if (d/w).is_dir() and any(f.split('_')[-1].split('.')[0] in ('AttackC','AttackSC','AttackMC') for f in os.listdir(d/w)):
                                own.setdefault(pos[0],set()).add(int(w[1:]))
    w0=[]
    for _,r in values(a,0):
        if r[0]=='None' or r[an] in ('None','[]',''):continue
        anis=ast.literal_eval(r[an])
        b=[x[3:-3] for x in anis if x.startswith('AB_') and x.endswith('_W0')]
        alts=[alt for alt in ast.literal_eval(r[0]) if not any(k.lstrip('!').startswith(('AID_','PID_')) for k in alt)]
        if b and alts:w0.append((alts,b[0]))
    def base(jid,sex):
        keys={jid,sex,MOVEKEY.get(J.get(jid,2),'')}
        hit=None
        for alts,b in w0:
            for alt in alts:
                pos={k for k in alt if not k.startswith('!')};neg={k[1:] for k in alt if k.startswith('!')}
                if pos<=keys and not neg&keys:hit=b
        return hit
    def ok(jid,sex,t):
        b=base(jid,sex);return bool(b) and has(b,WFOLDER[t])
    def types(jid):return [t for t in sorted(items) if (J.get(jid,78+t) or 0)>0]
    memo={}
    def pool(jid,sex,tier):
        if (jid,sex,tier) not in memo:memo[jid,sex,tier]=_pool(jid,sex,tier)
        return list(memo[jid,sex,tier])
    def _pool(jid,sex,tier):
        return [k for t in types(jid) if ok(jid,sex,t) for k,v in items[t] if v is None or tier-1<=v<=tier]
    def magical(jid):
        # Job has no magic-class flag; a class counts as magical when it can use 黒魔 or 白魔
        # and its first stat block has 魔力 (field 25) at least 力 (field 24).
        return any((J.get(jid,78+t) or 0)>0 for t in (5,6)) and (J.get(jid,25) or 0)>=(J.get(jid,24) or 0)
    def allow(jid,vanilla=None):
        """The item 種類 the demo may show for a class (owner, 2026-12-22): magical classes
        always cast (バイヴ・カハ black magic only), ジ・エターナル (The Eternal) always uses an
        axe, other classes use physical weapons, or magic if they have no physical type.
        A class with its own critical clip (own) keeps to the types that play it, plus the
        type its vanilla row shows (聖天翼兵's lance, 踊り子's bow)."""
        if jid=='JID_バイヴ・カハ':return {BLACK}
        if jid=='JID_ジ・エターナル':return {2}
        ts={5,6} if magical(jid) else ({t for t in types(jid) if t<5} or {5,6})
        if jid in own:
            keep={t for t in ts if WFOLDER[t] in own[jid]}|({vanilla} & ts)
            ts=keep or ts
        return ts
    def pick(jid,sex,rng,own_item):
        # The class's vanilla item stays one of the choices (the ザ・ classes' own weapons) when
        # its 種類 is allowed, or when nothing else is (戦象兵's 踏みならし).
        ts=allow(jid,I.get(own_item,4))
        c=[k for k in pool(jid,sex,TIER.get(J.get(jid,3),4)) if I.get(k,4) in ts or (k in FISTS and jid not in ('JID_バイヴ・カハ','JID_ジ・エターナル'))]
        if I.get(own_item,4) in ts or not c:c.append(own_item)
        return rng.choice(sorted(set(c)))
    pick.magical=magical;pick.allow=allow;pick.own=own
    return pick,pool,items,types,ok,base

def build(raw,gd,only=None,plan=None):
    """only: a test table where every group shows just these units, ungated.
    plan: a test table, {group: [(pid, jid, iid, flags)]}, rows exactly as given, ungated."""
    f=IsFile(raw)
    typ,gs=groups(f)
    fields={name:off for name,_,_,off in typ['fields']}
    P=SK(gd/'Person.bin'); J=SK(gd/'Job.bin')
    roster=[k for k in P.rows if P.get(k,3)&1]
    personal,tagged=looks(gd)
    ride=mounts(gd)
    pick=arms(gd)[0]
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
    known={c[0] for _,cl in sets.values() for c in cl}
    for jid,iid in ADDED.items():
        assert jid not in known and J.get(jid,10) in (1,2)
        sets[latest][1].add((jid,iid,(),8))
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
                    sex=P.get(pid,32)
                    if avatar:
                        # jobintro.py makes the avatar take its look from these keys (MARK).
                        sx=rng.choice('男女')
                        keys=[jobintro.MARK,sx]+[rng.choice(k) for _,k,_ in jobintro.LOOK]
                        keys+=[rng.choice(('AID_イシュマールフード','AID_フード無し'))]+(['マント無し'] if rng.random()<.3 else [])
                        sex=1 if sx=='男' else 2
                    # Female-only classes have only female rider animations (no AB_999ME), and the game
                    # takes the avatar's rider sex from the save: Ishmal on a pegasus stood beside it
                    # in game (2026-12-22). So the avatar never gets one, whatever its row sex.
                    legal=[c for c in classes if c[0] in allowed and (J.get(c[0],4)!=2 or (sex==2 and not avatar))]
                    if not legal:skipped.setdefault(pid,set()).add(n);continue
                    jid,iid,mount,cc=rng.choice(legal)
                    if jid in ride:
                        # A random mount of the class's own kind replaces the vanilla row's RID flag.
                        rid=rng.choice(sorted(ride[jid]));coat=rng.choice(ride[jid][rid])
                        mount=[rid]+([coat] if coat else [])
                    # A random weapon the class can use, at its rank's tier, with animations for it.
                    iid=pick(jid,'男' if sex==1 else '女',rng,iid)
                    flags=list(mount)+['デフォルト衣装']+keys+(['FWALT'] if alt and rng.random()<.5 else [])+(['FWT3'] if late and rng.random()<.5 else [])
                    new.append((pid,jid,iid,flags,cu|cc))
        rng.shuffle(new)
        if plan is not None:new=[(p,j,i,list(fl),0) for p,j,i,fl in plan.get(n,[])]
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
            assert r[8] is None
            if plan is not None:continue
            assert r[0] in variants and 'デフォルト衣装' in r[6]
            assert only or r[0] in sets[gate(rows)][0]
            assert 'FWALT' not in r[6] or variants[r[0]][1]
            assert J.get(r[1],4)!=2 or P.get(r[0],32)==2
            assert (P.get(r[0],32)==3)==(jobintro.MARK in r[6])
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
