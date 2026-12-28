"""Rider outfits in the latest stage: their rows, which body each unit gets in each class (a later matching row wins), and their models.
argv (optional): an AssetTable.bin to run route() on instead of the stage's, and a folder with outfits (Character/CD) for sessions without the game's files."""
from rider_outfits import *
import numpy as np
import bfresw as B
from mount_capes_table import BODIES,FLYERS,PEGASI
if sys.argv[1:]==['--table-only']:
    before=data=(work/(work/'latest.txt').read_text().strip()/'Mods'/TABLE).read_bytes()
elif len(sys.argv)>1:before=Path(sys.argv[1]).read_bytes();data=route(before);got=files(*sys.argv[2:3])
else:
    out=work/(work/'latest.txt').read_text().strip()/'Mods'
    before=data=(out/TABLE).read_bytes();got=files();assert all((out/r).read_bytes()==b for r,b in got.items())
assert route(data)==data
ALL={**RIDERS,**NEAR,**WHOLE};on=lambda j,l:any(j in (o,o+'下馬') for o in l)
def worn(copy_,j):
    """which copy goes with a class; None: the outfit itself, or this mod's other copy of it (CD_042r)"""
    if j.endswith('下馬') and copy_ in SLIT:return None   # on foot the skirt is closed
    if on(j,WYVERN) and copy_ in DRAPED:return SEAT.get(copy_)
    return FULL.get(copy_,copy_) if on(j,OSTRICH) else copy_
T=rules(data);new={i for i,(c,m) in enumerate(T) if plain(m) in ALL};N=[r for i,r in enumerate(T) if i not in new]   # N: the table without rider versions
assert len(new)==len(rows(T)) and [m for m,_ in rows(T)]==list(dict.fromkeys(m for m,_ in rows(T)))
# a unit's rows only (the others never match)
units={a for _,a in RIDERS.values()}
J=jobs();n=0
KEYS={*J,'FWSW','AID_マルティラ','SID_[e]FW_mk_MariaLook','3部','デフォルト衣装','男','女','FWT3','FWALT','BMAP','施設戦闘','弓','剣','拠点','ダンジョン','デモ','劇場','JID_無職','JID_ソードマスター','JID_戦車兵','JID_ジ・エターナル'}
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
PART=os.environ.get('PART')   # '0/3': only every third unit, to run the parts side by side
for aid in sorted(units)[int(PART[0]) if PART else 0::int(PART[2]) if PART else 1]:
    Z_=[(c,m) for c,m in N if m and 'FWALT' not in str(c)];A,Z=mine(T,aid),mine(N,aid);game=[r for r in Z if not COPY.fullmatch(r[1]) or not any('デフォルト衣装' in a for a in r[2])];own={s:k for k,(s,a) in RIDERS.items() if a==aid}
    for look in ((),('FWT3',),('FWALT',),('FWT3','FWALT'),('3部',),('FWT3','3部'),('FWT3','3部','FWSW')):
        for sex in ('男','女'):
            for j in J:
                for x in ((),('BMAP',),('施設戦闘',),('弓',),('剣',),('BMAP','剣'),('BMAP','弓')):
                    k={aid,'デフォルト衣装',j,sex,*look,*x};was=body(game,k);src=plain(was)   # what the unit wears there without copies
                    now=body(A,k);n+=1
                    if src in own and ('BMAP' in x or '施設戦闘' in x and not j.endswith('下馬')):assert now==(worn(own[src],j)+was[len(src):] if worn(own[src],j) else body(Z,k)),(aid,j,look,x,was,now)   # with the same parts hidden
                    else:assert now==body(Z,k),(aid,j,look,x,was,now)
                for x in ('BMAP',*(() if j.endswith('下馬') else ('施設戦闘',))):
                  k={aid,j,sex,*look,x};w=body(A,k)   # in the class outfit: nothing changes, but the alternate look comes with every class
                  v=body(Z,k)
                  if plain(v) in own and any(aid in a and not any(t=='デフォルト衣装' or t.startswith('JID_') for t in a) for c,m in Z_ if m==v for a in c):assert w==(worn(own[plain(v)],j)+v[len(plain(v)):] if worn(own[plain(v)],j) else v),(aid,j,look)   # worn in every class
                  elif 'FWALT' not in look:assert w==v
                k={aid,j,sex,*look};assert body(A,k)==body(Z,k),(aid,j,look);n+=1
                for place in ('拠点','ダンジョン','デモ','劇場'):
                    k={aid,'デフォルト衣装',j,sex,place,*look};assert body(A,k)==body(Z,k) and plain(body(A,k)) not in ALL,(aid,j,place);n+=1
            for j in ('JID_無職','JID_ソードマスター','JID_戦車兵','JID_ジ・エターナル'):
                k={aid,'デフォルト衣装',j,sex,*look};assert body(A,k)==body(Z,k);n+=1
for other in ('AID_オーケル',):
    A,Z=mine(T,other),mine(N,other)
    for j in J:assert body(A,{other,'デフォルト衣装',j,'FWT3'})==body(Z,{other,'デフォルト衣装',j,'FWT3'})
# Marna with the switch and as a stand-in: the rider version only where the game gives her CD_104, and Maria's where it gives CD_105
A,Z=mine(T,'AID_マーナ'),mine(N,'AID_マーナ')
def mahna(b,who,j):
    src=plain(b);k={'CD_104':'CD_v04','CD_105':'CD_v05'}.get(src) if (src=='CD_105')==bool(who) else None
    return worn(k,j) or src if k else b
for sw in ((),('FWSW',)):
    for p3 in ((),('FWT3',),('FWT3','3部')):
        for who in ((),('AID_マルティラ',),('SID_[e]FW_mk_MariaLook',)):
            for j in J:
                k={'AID_マーナ','デフォルト衣装',j,'女',*sw,*p3,*who};a,b=body(A,k),body(Z,k);n+=1
                for x in ('BMAP','施設戦闘'):
                    q=k|{x};want=body(Z,q);assert body(A,q)==(want if x!='BMAP' and j.endswith('下馬') else mahna(want,who,j)),(sw,p3,who,j,x)
                assert a==b,(sw,p3,who,j,a,b)
# a dungeon encounter: no rider version for any unit, look and outfit setting
for new_,(src,aid) in RIDERS.items():
    A=mine(T,aid)
    for j in J:
        for look in ((),('FWT3',),('FWALT',),('FWT3','FWALT')):
            for x in ((),('弓',),('剣',),*([('施設戦闘',)] if j.endswith('下馬') else []),('ダンジョン',)):
                for d in ((),('デフォルト衣装',)):
                    for sex in ('男','女'):assert plain(body(A,{aid,j,sex,*look,*x,*d})) not in ALL,(new_,j,look);n+=1
print(n,'unit and class cases passed')
if sys.argv[1:]==['--table-only']:sys.exit(0)
def links(d):
    """the texture links of a .matb: matb_parse in bfresw.py leaves out the blend records. A material's last two header words are their number (0 or 1) and
    their entries; the record follows the textures: 'blend' in 16 bytes, a word, then a name in 32 bytes and a word for each entry"""
    word=lambda p:int.from_bytes(d[p:p+4],'little')
    ver,count,p,out=word(0)&0xffff,word(4),8,[]
    for _ in range(count):
        params,texs,blend,entries=[word(p+80+4*i) for i in range(4)] if ver==2 else [word(p+80),word(p+84),0,0];p+=96 if ver==2 else 92   # version 1 has one word there and no records
        for _ in range(params):p+=36+4*word(p+32)
        out+=[d[p+0x80*i:p+0x80*i+0x80] for i in range(texs)];p+=0x80*texs;assert blend in (0,1)
        if blend:assert d[p:p+16]==b'blend'.ljust(16,b'\0');p+=20+36*entries
    assert p==len(d);return out
for copy_,(src,aid) in ALL.items():
    if copy_ in NEAR:full=next(k for k,v in FULL.items() if v==copy_);assert copy_ not in BODIES and (copy_ in FLYERS)==(full in FLYERS),'the cape fix must know the copy '+copy_   # worn on the ostrich only
    elif copy_ in WHOLE:assert copy_ not in BODIES and (copy_ in FLYERS)==(src in FLYERS),'the cape fix must know the copy '+copy_   # on the wyvern only
    elif src[3:] in DESIGNED:assert copy_ not in {*BODIES,*FLYERS,*PEGASI},'a riding cape keeps its own cloth settings: '+copy_
    else:assert (src in BODIES)==(copy_ in BODIES) and BODIES.get(src)==BODIES.get(copy_),'the cape fix must know the copy '+copy_
    d,m=[decode(got[r]) if (r:=f'romfs/Character/CD/{copy_[3:]}/{copy_}.{e}.zst') in got else None for e in ('bfres','matb')]
    assert src.encode() not in d
    names=[]
    for name,P,uv,F,at in B.bfres_shapes(d):
        names.append(name);assert np.isfinite(P).all() and abs(P).max()<3 and F.max()<len(P)
    assert names==[q.replace(src,copy_) for q in names] and any('hadow' in q for q in names)
    if m is None:continue
    assert src.encode() not in m and m.count(copy_.encode()+b'_')>=1
    import pack
    orig=(source(src,'matb')+[p for p in [Path(q)/src[3:]/f'{src}.matb.zst' for q in sys.argv[2:3]] if p.is_file()])[0]
    assert m==pack.matb(decode(orig.read_bytes()),src,copy_)
    _,o,l=B.bfres_bntx(d);tex={q.name for q in B.bntx_parse(d[o:o+l])['texs']}
    link=[e for e in links(m) if copy_.encode() in B._cs(e[4:])]
    assert link and all(B._cs(e[4:]) in tex for e in link)
    print(copy_,'for',src,aid,':',len(names),'shapes,',len(link),'texture links')
print(len(ALL),'models passed')
