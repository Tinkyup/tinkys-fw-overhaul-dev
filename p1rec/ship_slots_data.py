"""Twelve enemy slots per side on the two ship maps with flying enemies, Dispos/Tr022E_2.bin (EC_船上_2) and Tr022E_4.bin
(EC_船上_4). deploy/skirmish12.py (2026-11-26) raised the other 42 encounter maps from 6 to 12 and left these two, so a
group of ten to fourteen there fought with six (owner's autosave 008, Panja Bay, 2026-12-23).

The enemies of these maps start over open sea, and the base game sends only flyers there. New slots go on TID_海 tiles
a flyer can enter (Terrain.bin, 移動タイプ 8), one beside each of the side's own six, one tile or more inside the
map part, on the same side of the ship and no closer to a player slot than the side's nearest own slot. Each new row is a copy of
the nearest 1x1 row of its side with its own position and row number; nothing else changes.

argv: [romfs folder] [--backup folder]. Always built from the backup; a finished file is only checked."""
import sys,struct,shutil,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'p1rec'),str(root),str(root/'gd')]
from isfile import IsFile
from isschema import Schema
from dump import cell
from part3_mix_data import Table
MAPS={'Tr022E_2':'Enc2','Tr022E_4':'Enc4'};SIDES=('Enemy1','Enemy2');N=12;FLY=8

def sea(sub):
    """tiles of the map part a flyer can start on, one tile or more inside its edge"""
    G=root/'gd/x/GameData';T=Table((G/'Terrain.bin').read_bytes());j=json.loads((G/'Terrains/Tr022.txt').read_text())
    s=next(s for s in j['submaps'] if s['name']==sub);x0,z0,w,h=s['offsetX'],s['offsetZ'],s['sizeX'],s['sizeZ']
    g={(x,z):[j['unders'][z*32+x],j['uppers'][z*32+x]] for x in range(x0,x0+w) for z in range(z0,z0+h)}
    for l,k in (('unders',0),('uppers',1)):
        for e in s[l]:
            if (e['x'],e['z']) in g:g[e['x'],e['z']][k]=e['tid']
    row=T.rows('地形コスト')[T.get('地形属性',T.rows('地形属性')['TID_海'],'コスト')];names=list(T.fields('地形コスト'))
    assert 0<T.get('地形コスト',row,names[FLY])<99
    return {c for c,(u,o) in g.items() if u=='TID_海' and o in ('','TID_無し') and x0<c[0]<x0+w-1 and z0<c[1]<z0+h-1}

def parse(K):
    t=Schema(K);t=t.types[t.inst[0]['type']];F={f[0]:f for f in t['fields']};out={}
    for at,name in K.labels:
        if name=='配置':continue
        n=struct.unpack_from('<H',K.data,at+0x12)[0];kind,first=K.target(at+0x20);assert kind=='d'
        out[name]=(at,first,n)
    return t['rs'],F,out
def slots(K,F,rs,first,n):return [tuple(cell(K,first+rs*r,F[f]) for f in ('配置X','配置Z','サイズ')) for r in range(n)]
def tiles(s):return {(s[0]+a,s[1]+b) for a in range(max(1,s[2])) for b in range(max(1,s[2]))}
far=lambda a,b:max(abs(a[0]-b[0]),abs(a[1]-b[1]))

def pick(K,sub):
    """{side: [(tile, index of the row to copy)]}"""
    rs,F,G=parse(K);S={g:slots(K,F,rs,first,n) for g,(_,first,n) in G.items()};free=sea(sub)
    players=[s for g in S if g.startswith('Player') for s in S[g]]
    used=set().union(*(tiles(s) for v in S.values() for s in v));out={}
    for g in SIDES:
        own=S[g];assert len(own)==6
        near=min(far(s,p) for s in own for p in players);lo,hi=min(p[1] for p in players),max(p[1] for p in players)
        above=min(s[1] for s in own)>hi;assert above or max(s[1] for s in own)<lo
        out[g]=[]
        for s in own:   # one new slot beside each of the six, so both halves of the side grow
            c=min((min(abs(c[0]-x)+abs(c[1]-z) for x,z in tiles(s)),c) for c in free-used if min(far(c,p) for p in players)>=near and (c[1]>hi if above else c[1]<lo))[1]
            out[g].append((c,min((abs(c[0]-q[0])+abs(c[1]-q[1]),i) for i,q in enumerate(own) if q[2]<2)[1]));used.add(c)
    return out

def build(raw,sub):
    K=IsFile(raw)
    for g,new in pick(K,sub).items():
        rs,F,G=parse(K);at,first,n=G[g];end=first+rs*n
        line=max([struct.unpack_from('<H',K.data,a+rs*r+0x16)[0] for _,a,c in G.values() for r in range(c)]+[struct.unpack_from('<H',K.data,a+0x16)[0] for a,_,_ in G.values()])
        rows=[(bytes(K.data[first+rs*i:first+rs*(i+1)]),{a-first-rs*i:v for a,v in K.ptr.items() if first+rs*i<=a<first+rs*(i+1)}) for _,i in new]
        K.insert(end,rs*len(new))
        for k,((c,_),(data,ptr)) in enumerate(zip(new,rows)):
            o=end+rs*k;K.data[o:o+rs]=data
            for a,v in ptr.items():K.ptr[o+a]=v
            struct.pack_into('<H',K.data,o+0x10,n+k);struct.pack_into('<H',K.data,o+0x16,line+1+k)
            struct.pack_into('<bb',K.data,o+F['配置X'][-1],*c)
        at=parse(K)[2][g][0];struct.pack_into('<H',K.data,at+0x12,n+len(new))
    return K.encode()

def verify(now,old,sub):
    A,B=IsFile(old),IsFile(now);SA,SB=Schema(A),Schema(B);rs,F,G=parse(A);rs2,F2,H=parse(B);new=pick(A,sub)
    assert rs==rs2 and list(G)==list(H) and list(F)==list(F2)
    value=lambda K,o:{f:cell(K,o,F[f]) for f in F}
    for g in G:
        (_,a,n),(_,b,m)=G[g],H[g];assert m==n+(6 if g in SIDES else 0)
        for r in range(n):assert value(A,a+rs*r)==value(B,b+rs*r) and A.data[a+rs*r+16:a+rs*r+32]==B.data[b+rs*r+16:b+rs*r+32]
        for r,(c,i) in enumerate(new.get(g,[]),n):
            v=dict(value(A,a+rs*i));v['配置X'],v['配置Z']=c;assert value(B,b+rs*r)==v and cell(B,b+rs*r,F['サイズ'])==0
    S=[tiles(s) for g in SIDES for s in slots(B,F,rs,H[g][1],12)];assert sum(map(len,S))==len(set().union(*S)),'slots overlap'
    return {g:[c for c,_ in v] for g,v in new.items()}

def main(argv):
    backup=None
    if '--backup' in argv:i=argv.index('--backup');backup=Path(argv[i+1]);argv=argv[:i]+argv[i+2:]
    romfs=Path(argv[0]) if argv else root/'out143/04007EF01F8AE000/Mods/romfs'
    backup=backup or root/'p1rec/bak_shipslots'
    for d,sub in MAPS.items():
        path=romfs/f'GameData/Dispos/{d}.bin';keep=backup/path.name;raw=path.read_bytes();n=parse(IsFile(raw))[2]['Enemy1'][2]
        assert n in (6,N);old=raw if n==6 else keep.read_bytes();now=build(old,sub);got=verify(now,old,sub)
        if n==N:assert now==raw,'not a file this script wrote'
        else:
            backup.mkdir(parents=True,exist_ok=True);assert not keep.exists() or keep.read_bytes()==raw,'backup differs'
            shutil.copy2(path,keep);path.write_bytes(now)
        print(d,'already applied, checked' if n==N else 'written',got)
if __name__=='__main__':main(sys.argv[1:])
