"""Rider outfits in the latest stage: their rows, which body each unit gets in each class (a later matching row wins), and their models.
argv (optional): an AssetTable.bin to run route() on instead of the stage's."""
from rider_outfits import *
import numpy as np
import bfresw as B
from mount_capes_table import BODIES
if len(sys.argv)>1:data=route(Path(sys.argv[1]).read_bytes());got=files()
else:
    out=work/(work/'latest.txt').read_text().strip()/'Mods'
    data=(out/TABLE).read_bytes();got={r:(out/r).read_bytes() for r in files()}
    assert got==files()
assert route(data)==data
f=IsFile(data);fs=sheet(f,0)[1]['fields'];T=[(cell(f,o,fs[0]),cell(f,o,fs[1])) for o in offsets(f,0)]
def body(tokens):
    b=None
    for c,m in T:
        if m and any(a and all((t[1:] not in tokens) if t[0]=='!' else t in tokens for t in a) for a in c):b=m
    return b
n=0
for new,(src,aid,extra,jids) in RIDERS.items():
    for j in [j+d for j in jids for d in ('','下馬')]:
        for sex in ('男','女'):
            assert body({aid,'デフォルト衣装',j,sex,*extra})==new,(new,j);n+=1
            for x in ('BMAP','施設戦闘'):assert body({aid,'デフォルト衣装',j,sex,x,*extra})==new+MAP.get(new,''),(new,j,x)
            assert body({aid,j,sex,*extra})!=new and body({'AID_ダヤン','デフォルト衣装',j,sex,*extra})!=new
            for x in extra:   # the unit's other looks keep their own outfit
                other=({aid,'デフォルト衣装',j,sex}|{y for y in extra if y[0]!='!'})^{x.lstrip('!')};assert body(other)!=new,(new,x)
        for place in ('拠点','ダンジョン','デモ','劇場'):
            for sex in ('男','女'):
                w=body({aid,'デフォルト衣装',j,sex,place,*extra});assert w!=new and (w is None or w[:6]==src[:6] or place=='ダンジョン'),(j,place,w);n+=1
    for j in ('JID_無職','JID_ソードマスター','JID_飛駝兵','JID_ペガサスナイト'):assert body({aid,'デフォルト衣装',j,*extra})[:6]==src[:6] and body({aid,'デフォルト衣装',j,*extra})!=new
    assert (src in BODIES)==(new in BODIES) and BODIES.get(src)==BODIES.get(new),'the cape fix must know the copy'
    d,m=[decode(got[f'romfs/Character/CD/{new[3:]}/{new}.{e}.zst']) for e in ('bfres','matb')]
    assert src.encode() not in d+m and m.count(new.encode()+b'_')>=1
    names=[]
    for name,P,uv,F,at in B.bfres_shapes(d):
        names.append(name);assert np.isfinite(P).all() and abs(P).max()<3 and F.max()<len(P)
    assert names==[q.replace(src,new) for q in names] and any('hadow' in q for q in names)
    mats=B.matb_parse(m[:-56] if m[-56:-51]==b'blend' else m)['mats'];   # some outfits end in a blend record of 56 bytes
    _,o,l=B.bfres_bntx(d);tex={q.name for q in B.bntx_parse(d[o:o+l])['texs']}
    own=[e for q in mats for e in q['texs'] if new.encode() in B._cs(e[4:])]
    assert own and all(B._cs(e[4:]) in tex for e in own)
    print(new,'for',aid,':',len(names),'shapes,',len(own),'texture links')
print(n,'unit and class cases passed')
