"""Reliance.bin: combat support bonuses (特殊支援) for the added bond units, following the game's pattern:
one row per close pair, one bonus per row (+1 to a stat or +5 to a rate), and the pair's affinity in 支援一覧 is 2+.
- Castor: the game already has 8 rows; the 4 partners still at affinity 1 in the bond table go to 2.
- Long: the game's 6 rows already match his affinities.
- Fortuna, Maria: no rows in the game -> new rows below (+ affinity 2 for the non-Eshmel pairs)."""
import sys,struct; sys.path.insert(0,'/home/claude/work72'); sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work33')
from isfile import IsFile
from isschema import Schema
from dump import key,cell
P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Reliance.bin'
F=IsFile(open('/home/claude/p1rec/Reliance.before_addedspecial.bin','rb').read()); S=Schema(F)
FLD=['物攻','魔攻','物防','魔防','命中','回避','必殺','必避','攻速']
NEW=[  # (first in bond order, second, bonus field, value)
 ('イシュマール','フォトナ','必避',5),
 ('ジュラ','フォトナ','魔防',1),('マーズ','フォトナ','物攻',1),('スミルノス','フォトナ','命中',5),('クレール','フォトナ','魔攻',1),('カーラ','フォトナ','回避',5),
 ('イシュマール','マーナ','回避',5),
 ('セオドラ','マーナ','命中',5),('レダ','マーナ','回避',5),('ノクチュラ','マーナ','必殺',5),('ダンテ','マーナ','攻速',1)]
AFF2=[('ベルトラン','カストール'),('ティアラ','カストール'),('ピーテル','カストール'),('ゴライアス','カストール')]+[(a,b) for a,b,_,_ in NEW if a!='イシュマール']
# bond affinities
i0=S.inst[0]; t0=S.types[i0['type']]; RID=[key(F,i0['rows']+t0['rs']*r)[4:] for r in range(i0['count'])]
f0=t0['fields'][0]
for a,b in AFF2:
    i,j=RID.index(a),RID.index(b); assert i<j
    o=i0['rows']+t0['rs']*i+f0[3]; cnt,es=struct.unpack_from('<HH',F.data,o); arr=F.ptr[o+8]; assert arr[0]=='d' and cnt==77 and es==1,(cnt,es,arr)
    assert F.data[arr[1]+j]==1,(a,b,F.data[arr[1]+j]); F.data[arr[1]+j]=2
# special rows
ins=S.inst[1]; t=S.types[ins['type']]; rs=t['rs']; old=ins['count']; start=ins['rows']; end=start+rs*old
off={f[0]:f[3] for f in t['fields']}
have={(str(cell(F,start+rs*r,t['fields'][0]))[4:],str(cell(F,start+rs*r,t['fields'][1]))[4:]) for r in range(old)}
assert not any((a,b) in have or (b,a) in have for a,b,_,_ in NEW)
idmax=max(struct.unpack_from('<H',F.data,start+rs*r+0x16)[0] for r in range(old))
F.insert(end,rs*len(NEW)); F.data[end:end+rs*len(NEW)]=bytes(rs*len(NEW))
for n,(a,b,fld,val) in enumerate(NEW):
    assert RID.index(a)<RID.index(b)
    o=end+rs*n; struct.pack_into('<HHH',F.data,o+0x10,old+n,1,0); struct.pack_into('<H',F.data,o+0x16,idmax+1+n)
    F.set_ptr(o+off['対象１'],('s','PID_'+a)); F.set_ptr(o+off['対象２'],('s','PID_'+b))
    struct.pack_into('<h',F.data,o+off[fld],val)
at=ins['at']+(rs*len(NEW) if ins['at']>=end else 0)
assert struct.unpack_from('<H',F.data,at+0x12)[0]==old; struct.pack_into('<H',F.data,at+0x12,old+len(NEW))
open(P,'wb').write(F.encode())
# verify
F2=IsFile(open(P,'rb').read()); S2=Schema(F2); V=IsFile(open('/home/claude/p1rec/Reliance.before_addedspecial.bin','rb').read()); SV=Schema(V)
for k,(a,b) in enumerate(zip(S2.inst,SV.inst)):
    ta,tb=S2.types[a['type']],SV.types[b['type']]
    n=min(a['count'],b['count']); same=all([str(cell(F2,a['rows']+ta['rs']*r,f)) for f in ta['fields']]==[str(cell(V,b['rows']+tb['rs']*r,f)) for f in tb['fields']] for r in range(n))
    print(a['name'],b['count'],'->',a['count'],'old rows same' if same else 'old rows DIFFER')
i1=S2.inst[1]; t1=S2.types[i1['type']]
for r in range(old-1,i1['count']): print([str(cell(F2,i1['rows']+t1['rs']*r,f)) for f in t1['fields']], F2.data[i1['rows']+t1['rs']*r+0x10:i1['rows']+t1['rs']*r+0x18].hex())
print('size',len(open(P,'rb').read()),'mod 8',len(open(P,'rb').read())%8)
