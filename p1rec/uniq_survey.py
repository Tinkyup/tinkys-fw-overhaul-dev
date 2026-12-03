import sys,re;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor')
from bat2 import real_records
import fefw_core as core
h=core.id_hash
ADD={'PID_フォトナ':'IID_フォルタナーの聖杖','PID_マーズ':'IID_マーズの熱石','PID_スミルノス':'IID_ゼピュロスの盾','PID_カーラ':'IID_カーラの聖針',
     'PID_アウロラ':'IID_アウロラの守護布','PID_エスメラルダ':'IID_魔槍グランシーダ','PID_セオドラ':'IID_マハマドゥの槍','PID_ベルトラン':'IID_赤き斧'}
FAM={}
for p,it in ADD.items():
    FAM[h(p)]=(p,it,{h(it)}|{h(it+s) for s in ('＋１','＋２','＋３','＋４','＋５','＋６','＋７','＋８','＋９','改','解','砕','凰')}|({h('IID_ザルモクシス'),h('IID_赤き斧解')} if 'IID_赤き斧'==it else set()))
fn=sys.argv[1]; f=core.SaveFile(core.unpack(open('/home/claude/out175/000/'+fn,'rb').read()))
out=[]
for blk in ('UnitPool','GameUserData'):
    for u in real_records(f,blk):
        if u.person in FAM:
            ids=[i.id for i in core.unit_items(f,u)]
            out.append((blk[0],FAM[u.person][0][4:],len(ids),any(i in FAM[u.person][2] for i in ids)))
print(fn,out,flush=True)
