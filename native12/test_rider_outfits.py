"""Rider outfits in the latest stage: their rows, which body each unit gets in each class (a later matching row wins), and their models.
argv (optional): an AssetTable.bin to run route() on instead of the stage's, and a folder with outfits (Character/CD) for sessions without the game's files."""
from rider_outfits import *
import numpy as np
import bfresw as B
from mount_capes_table import BODIES
if len(sys.argv)>1:before=Path(sys.argv[1]).read_bytes();data=route(before);got=files(*sys.argv[2:3])
else:
    out=work/(work/'latest.txt').read_text().strip()/'Mods'
    before=data=(out/TABLE).read_bytes();got=files();assert all((out/r).read_bytes()==b for r,b in got.items())
assert route(data)==data
T=rules(data);new={i for i,(c,m) in enumerate(T) if plain(m) in RIDERS};N=[r for i,r in enumerate(T) if i not in new]   # N: the table without rider versions
assert len(new)==len(rows(T)) and [m for m,_ in rows(T)]==list(dict.fromkeys(m for m,_ in rows(T)))
# a unit's rows only (the others never match)
units={a for _,a in RIDERS.values()}
J=jobs();n=0
KEYS={*J,'デフォルト衣装','男','女','FWT3','FWALT','BMAP','施設戦闘','弓','剣','拠点','ダンジョン','デモ','劇場','JID_無職','JID_ソードマスター','JID_戦車兵','JID_ジ・エターナル'}
def mine(T,aid):
    """the rows that can match the cases below: [(what must be there, what must not), ...], 体モデル, conditions"""
    out=[]
    for c,m in T:
        l=[({t for t in a if t[0]!='!'},{t[1:] for t in a if t[0]=='!'}) for a in c if a];l=[a for a in l if a[0]<=KEYS|{aid}]
        if m and l:out.append((l,m,c))
    return out
def body(T,k):
    for l,m,_ in reversed(T):
        for a,b in l:
            if a<=k and not b&k:return m
for aid in sorted(units):
    A,Z=mine(T,aid),mine(N,aid);game=[r for r in Z if not COPY.fullmatch(r[1]) or not any('デフォルト衣装' in a for a in r[2])];own={s:k for k,(s,a) in RIDERS.items() if a==aid}
    for look in ((),('FWT3',),('FWALT',),('FWT3','FWALT')):
        for sex in ('男','女'):
            for j in J:
                for x in ((),('BMAP',),('施設戦闘',),('弓',),('剣',),('BMAP','剣'),('BMAP','弓')):
                    k={aid,'デフォルト衣装',j,sex,*look,*x};was=body(game,k);src=plain(was)   # what the unit wears there without copies
                    now=body(A,k);n+=1
                    if src in own:assert now==own[src]+was[len(src):],(aid,j,look,x,was,now)   # with the same parts hidden
                    else:assert now==body(Z,k),(aid,j,look,x,was,now)
                k={aid,j,sex,*look};w=body(A,k)   # in the class outfit: nothing changes, but the alternate look comes with every class
                if 'FWALT' not in look:assert w==body(Z,k)
                for place in ('拠点','ダンジョン','デモ','劇場'):
                    k={aid,'デフォルト衣装',j,sex,place,*look};assert body(A,k)==body(Z,k) and plain(body(A,k)) not in RIDERS,(aid,j,place);n+=1
            for j in ('JID_無職','JID_ソードマスター','JID_戦車兵','JID_ジ・エターナル'):
                k={aid,'デフォルト衣装',j,sex,*look};assert body(A,k)==body(Z,k);n+=1
for other in ('AID_ダヤン','AID_セオドラ','AID_オーケル'):
    A,Z=mine(T,other),mine(N,other)
    for j in J:assert body(A,{other,'デフォルト衣装',j,'FWT3'})==body(Z,{other,'デフォルト衣装',j,'FWT3'})
print(n,'unit and class cases passed')
for copy_,(src,aid) in RIDERS.items():
    assert (src in BODIES)==(copy_ in BODIES) and BODIES.get(src)==BODIES.get(copy_),'the cape fix must know the copy '+copy_
    d,m=[decode(got[r]) if (r:=f'romfs/Character/CD/{copy_[3:]}/{copy_}.{e}.zst') in got else None for e in ('bfres','matb')]
    assert src.encode() not in d
    names=[]
    for name,P,uv,F,at in B.bfres_shapes(d):
        names.append(name);assert np.isfinite(P).all() and abs(P).max()<3 and F.max()<len(P)
    assert names==[q.replace(src,copy_) for q in names] and any('hadow' in q for q in names)
    if m is None:continue
    assert src.encode() not in m and m.count(copy_.encode()+b'_')>=1
    mats=B.matb_parse(m[:-56] if m[-56:-51]==b'blend' else m)['mats']   # some outfits end in a blend record of 56 bytes
    _,o,l=B.bfres_bntx(d);tex={q.name for q in B.bntx_parse(d[o:o+l])['texs']}
    link=[e for q in mats for e in q['texs'] if copy_.encode() in B._cs(e[4:])]
    assert link and all(B._cs(e[4:]) in tex for e in link)
    print(copy_,'for',src,aid,':',len(names),'shapes,',len(link),'texture links')
print(len(RIDERS),'models passed')
