import sys;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor')
from bat2 import real_records
import fefw_core as core
h=core.id_hash; MARIA=h('PID_マーナ'); BOW=h('IID_ヘダグの弓＋３'); SIL=h('IID_銀の剣＋３'); MOON=h('IID_天弦・月白')
fn=sys.argv[1]; f=core.SaveFile(core.unpack(open('/home/claude/out175/000/'+fn,'rb').read()))
out=[]
for blk in ('UnitPool','GameUserData'):
    for u in real_records(f,blk):
        if u.person!=MARIA: continue
        ids=[i.id for i in core.unit_items(f,u)]
        out.append((blk,BOW in ids,SIL in ids,MOON in ids,len(ids)))
print(fn,'editor units',len(f.units()),out,flush=True)
