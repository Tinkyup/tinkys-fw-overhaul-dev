"""Every battle map for the random title demo (owner, 2026-12-22: "add all maps to the demo map pool too").

The demo loads the row-0 戦場 of the group it plays (a BattleField 配置名) and stands the
player at the row's 中心X/中心Z cell centre -2.5 and the training enemy at +2.5 (0xa2579c,
0xa25c14), so the two occupy the cells (x-1,z-1) and (x,z). JobIntro has no camera field.

maps(gd) lists one BattleField 配置名 per map model (フィールド名) that no vanilla group shows,
with a standing cell picked from the map's terrain grid (GameData/Terrains/<地形名>.txt,
32 columns, index z*32+x): both cells and their neighbours open ground, nothing tall
within two cells, as much open ground around as possible, then nearest the map centre.
The pick is the same for melee, magic and bows. Command-battle and world-map fields
(CmdBtl, Gmap) have no terrain grid here and are not added.
"""
import json
from pathlib import Path
from tables12 import *

OPEN={'TID_平地','TID_道','TID_草地','TID_砂漠','TID_城床','TID_床','TID_甲板','TID_砂地',
      'TID_悪路','TID_草地_SC00_15','TID_甲板_SC00_15'}
LOWOK={'','TID_無し'}
# 低い障害物 is in TALL: carts and crates (test copy 2026-12-22, a unit stood behind a cart wall).
TALL=('TID_低い障害物','TID_壁','TID_建物','TID_崖','TID_森','TID_深い森','TID_障害物','TID_低い壁','TID_岩','TID_帆柱',
      'TID_城壁','TID_山','TID_船体','TID_構造物','TID_鐘楼','TID_倒せる柱','TID_エリア外','TID__不可','TID_林')

def grid(gd,tr):
    # The mod and update 1.2 change no terrain grid: read the stage's copy if it has one,
    # else the game's (update 131072, then base).
    q=Path(gd)/'Terrains'/f'{tr}.txt'
    if not q.is_file():
        from common import ancestor
        q=ancestor(f'romfs/GameData/Terrains/{tr}.txt')
    t=json.loads(q.read_text(encoding='utf-8'))
    W,H=t['width'],t['height']
    def at(x,z):
        if not (0<=x<W and 0<=z<H):return None,None
        return t['unders'][z*32+x],t['uppers'][z*32+x]
    return W,H,at

# Stand cells moved off a step (owner, 2026-12-23: "in demo some maps the unit shows up from underneath
# the ground"). The demo stands both units at the corner heights of the map's height grid (raycast of the
# map collision, mask 0xb0000; see demo_heights.py), so a corner on or next to a ledge puts a unit at the
# wrong level. demo_ground.flat (offline, needs the game dump) rejects a cell with a grid step over 0.30 m
# within 2 m of either corner; demo_ground.main lists these replacements and test_jobintro.py checks them.
# In game 2026-12-23 (test copy, one map per run): SC11_10 (10,10) units in a white void, SC12_09 (11,15)
# a unit below the deck step. map: {old cell: new cell}; new maps take the cell spot() picks, then this.
# Camera spots (test copy 2026-12-23, fade-in pass): at SC00_06 (14,19) the camera started inside the magenta
# rock, at SCXX_00 (26,13) a cart wall stood in front of it. The new cells have open ground one cell all round
# (jobintro_maps grid) and a flat grid (demo_ground.flat); in game 2026-12-23, 3 showings each, the unit is in clear view.
STANDFIX={'SC11_09':{(12,17):(9,15)},
          'SC12_09':{(11,15):(11,16)},
          'SC14_06':{(8,17):(10,17)},
          'SC00_06':{(14,19):(3,12)},
          'SCXX_00':{(26,13):(13,16)}}
CAMFIX=('SC00_06','SCXX_00')
# Maps left out of the pool: in game the demo shows no ground there. SC11_10 (test copy 2026-12-23): units in a
# white void at both (10,10) (corner heights 3.42 / -7.5) and the flat (10,11) next to it; the visible map is not
# drawn around them, the cause of that is not known.
DROP={'SC11_10'}
def fixed(p,cell):
    return STANDFIX.get(p,{}).get(tuple(cell),tuple(cell))

# Tiers, strictest first: (neighbour ring that must be open, radius free of tall terrain).
TIERS=((1,2),(1,1),(0,1),(0,0))

def spot(gd,tr,only=None):
    W,H,at=grid(gd,tr)
    def ok(x,z):
        u,p=at(x,z);return u in OPEN and p in LOWOK
    def tall(x,z):
        u,p=at(x,z)
        if u is None:return True
        return any(s and s.startswith(TALL) for s in (u,p))
    def fits(x,z,ring,free):
        R=range(-ring,ring+1)
        if not all(ok(cx+i,cz+j) for cx,cz in ((x-1,z-1),(x,z)) for i in R for j in R):return False
        return not any(tall(x-1+i,z-1+j) for i in range(-free,free+2) for j in range(-free,free+2))
    for tier,(ring,free) in enumerate(TIERS):
        best=None
        for z in range(1,H):
            for x in range(1,W):
                if only and (x,z)!=only:continue
                if not fits(x,z,ring,free):continue
                room=sum(ok(x-1+i,z-1+j) for i in range(-3,5) for j in range(-3,5))
                k=(-room,(x-W/2)**2+(z-H/2)**2)
                if best is None or k<best[0]:best=(k,(x,z),room)
        if best:return best[1],best[2],tier
    return None

def maps(gd,used):
    a=IsFile((Path(gd)/'BattleField.bin').read_bytes());_,t=sheet(a,0);N=[q[0] for q in t['fields']]
    iT,iP,iF=N.index('地形名'),N.index('配置名'),N.index('フィールド名')
    # Only rows that name everything the vanilla demo maps name (test copy 2026-12-22: the
    # game crashed splitting an empty name, 0x142f700 from 0xa27a40 -> 0x13bd2a0; Tr034E_1 and
    # Tr044E_1 have no BGM, SC11_13 no 派生フィールド, every vanilla demo map has all of them).
    need=[N.index(k) for k in ('派生フィールド','sound_Dispos_ID','進撃BGM','戦闘BGM','スクリプト名','タイトル名')]
    by={};skipped=[]
    for _,r in values(a,0):
        if all(r[i] not in ('None','') for i in need):by.setdefault(r[iF],[]).append((r[iP],r[iT]))
        else:by.setdefault(r[iF],[]);skipped.append(r[iP])
    out=[];none=[]
    for model,v in by.items():
        if not v or any(p in used for p,_ in v):continue
        # Prefer the story map (SC..) of the model, then any other row.
        p,tr=sorted(v,key=lambda q:(not q[0].startswith('SC'),q[0]))[0]
        if p in DROP:continue
        s=spot(gd,tr)
        if s:s=(fixed(p,s[0]),)+tuple(s[1:])
        (out if s else none).append((p,tr,model)+(tuple(s) if s else ()))
    return out,none

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).parent))
    import jobintro_table as T
    gd=Path('/home/claude/gd/x/GameData')
    _,gs=T.groups(IsFile((gd/'JobIntro.bin').read_bytes()))
    used={rr[0][1][8] for _,rr in gs}
    a=IsFile((gd/'BattleField.bin').read_bytes());_,t=sheet(a,0);N=[q[0] for q in t['fields']]
    TR=[(r[N.index('配置名')],r[N.index('地形名')]) for _,r in values(a,0)]
    for h,rr in gs:
        m=rr[0][1][8];tr=dict((q[0],q[1]) for q in TR).get(m)
        print('vanilla',m,[(c,tr and spot(gd,tr,c)) for c in sorted({(r[9],r[10]) for _,r in rr[1:]})])
    out,none=maps(gd,used)
    for x in out:print('new',*x)
    print('no spot',none);print(len(out),'new maps')

def add(raw,gd):
    """JobIntro.bin with one new group per map from maps(): row 0 is group A's row 0 with
    its 戦場 set to the map, row 1 a copy of group A's first cast row standing on the
    picked cell (jobintro_table.build replaces the cast rows; a copy of a vanilla row adds
    no unit or class to its pool). Returns (raw, {map: cell})."""
    import struct
    from isschema import Schema
    f=IsFile(raw);s=Schema(f);[g]=s.inst;typ=s.types[g['type']];rs=typ['rs']
    fields={n:o for n,_,_,o in typ['fields']}
    n0=g['count'];old=g['rows']
    heads=[old+48*n for n in range(n0)]
    used=set()
    for h in heads:
        st=f.target(h+32)[1]
        used.add(f.target(st+fields['戦場'])[1])
    new,none=maps(gd,used)
    serial=0
    for h in heads:
        st=f.target(h+32)[1];cnt,=struct.unpack_from('<H',f.data,h+18)
        serial=max([serial,struct.unpack_from('<H',f.data,h+0x16)[0]]+[struct.unpack_from('<H',f.data,st+rs*j+0x16)[0] for j in range(cnt)])
    arr=f.append(bytes(48*(n0+len(new))))
    def copy(src,dst,size):
        f.data[dst:dst+size]=f.data[src:src+size]
        for k in [k for k in list(f.ptr) if src<=k<src+size]:f.ptr[dst+k-src]=f.ptr[k]
    for n,h in enumerate(heads):copy(h,arr+48*n,48)
    lab={h:n for n,h in enumerate(heads)}
    for l in f.labels:
        if l[0] in lab:l[0]=arr+48*lab[l[0]]
    A=f.target(heads[0]+32)[1]
    spots={}
    for k,(p,tr,model,cell,room,tier) in enumerate(new):
        n=n0+k;h=arr+48*n
        copy(heads[0],h,48)
        name=f'グループ_{p}'
        f.set_ptr(h+8,('s',name));f.labels.append([h,name]);f.labels.sort()
        rows=f.append(bytes(2*rs))
        copy(A,rows,rs);copy(A+rs,rows+rs,rs)
        f.set_ptr(rows+fields['戦場'],('s',p))
        f.data[rows+rs+fields['中心X']]=cell[0];f.data[rows+rs+fields['中心Z']]=cell[1]
        serial+=1;struct.pack_into('<H',f.data,h+0x16,serial)
        struct.pack_into('<HH',f.data,h+0x10,n,2)
        for j in range(2):serial+=1;struct.pack_into('<H',f.data,rows+rs*j+0x16,serial)
        f.set_ptr(h+32,('d',rows))
        spots[p]=cell
    struct.pack_into('<H',f.data,g['at']+0x12,n0+len(new))
    f.set_ptr(g['at']+0x28,('d',arr))
    return f.encode(),spots,new,none
