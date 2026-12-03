import sys,struct
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work72')
from sk import SK
from isfile import IsFile
from isschema import Schema
from transplant import Merger
from assetrows import AT
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
# ---- AnimSet: per-gun pegasus rows, only the magic attack slots (layered over AB_999FE_W5)
A=SK(G+'AnimSet.bin')
J={f[0]:j for j,f in enumerate(A.F)}
for gun,label in (('995','汎用女天馬格闘サラマンダー'),('994','汎用女天馬格闘ツェルベロス')):
    k=f'AB_{gun}FE_W5'
    A.clone('AB_999FE_W5',k)
    o=A.o(k)
    for j in range(1,len(A.F)):
        if A.F[j][1]=='string': A.K.ptr.pop(o+A.F[j][3],None)
    A.sptr(k,0,label)
    for slot,clip in (('AttackM1','AttackM1'),('AttackM2','AttackM2'),('AttackM3','AttackM1'),('AttackMC','AttackMC')):
        A.sptr(k,J[slot],f'AB_{gun}FE_W5_{clip}')
A.save(G+'AnimSet.bin')
# ---- AssetTable: flying + Salamander / Cerberus -> those rows (appended after the class rows)
D=IsFile(open(G+'AssetTable.bin','rb').read()); Src=IsFile(open(G+'AssetTable.bin','rb').read())
S=Schema(D); ins=[i for i in S.inst if i['name']=='アセットテーブル'][0]; t=S.types[ins['type']]; rs=t['rs']
n0=ins['count']
Merger(D,Src).insert_rows('アセットテーブル',None,[ins['rows']+rs*853,ins['rows']+rs*858],rs)
S=Schema(D); ins=[i for i in S.inst if i['name']=='アセットテーブル'][0]
fo={f[0]:f[3] for f in t['fields']}
for r,anim in ((n0,'AB_995FE_W5'),(n0+1,'AB_994FE_W5')):
    o=ins['rows']+rs*r
    # condition: '!飛行移動' -> '飛行移動'
    slot=o+fo['条件']; cnt,es=struct.unpack_from('<HH',D.data,slot); outer=D.target(slot+8)[1]
    hit=0
    for m in range(cnt):
        ic,ies=struct.unpack_from('<HH',D.data,outer+es*m); inner=D.target(outer+es*m+8)[1]
        for n in range(ic):
            k_,v=D.target(inner+8*n)
            if (D.pstr(v) if not isinstance(v,str) else v)=='!飛行移動': D.set_ptr(inner+8*n,('s','飛行移動')); hit+=1
    assert hit==1,hit
    # animation list -> just the pegasus gun row
    slot=o+fo['アニメ']; arr=D.target(slot+8)[1]
    struct.pack_into('<H',D.data,slot,1); D.set_ptr(arr,('s',anim))
open(G+'AssetTable.bin','wb').write(D.encode())
a=AT(G+'AssetTable.bin'); b=AT('/home/claude/p1rec/AssetTable.before_gunsplice.bin')
for r in (853,858,n0,n0+1): print(r,a.field('アセットテーブル',r,'条件'),a.field('アセットテーブル',r,'アニメ'),a.field('アセットテーブル',r,'右手'))
diff=[r for r in range(n0) for fn in ['条件','アニメ','体モデル','右手','左手'] if a.field('アセットテーブル',r,fn)!=b.field('アセットテーブル',r,fn)]
print('rows',n0,'->',a.nrows('アセットテーブル'),'other diffs',diff[:5])
A2=SK(G+'AnimSet.bin'); B2=SK('/home/claude/p1rec/AnimSet.before_gunsplice.bin')
for k in ('AB_995FE_W5','AB_994FE_W5'): print(k,{A2.F[j][0]:A2.get(k,j) for j in range(len(A2.F)) if A2.get(k,j)})
print('animset other diffs',[(k,j) for k in B2.rows for j in range(len(B2.F)) if B2.get(k,j)!=A2.get(k,j)][:5])
