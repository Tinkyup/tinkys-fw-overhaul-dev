import sys,struct;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor')
from bat2 import real_records,NAME
import fefw_core as core
h=core.id_hash
MARIA=h('PID_マーナ'); BOW=h('IID_ヘダグの弓＋３')
SILVER={h(x):x for x in ['IID_銀の剣','IID_銀の剣＋１','IID_銀の剣＋２','IID_銀の剣＋３']}
def run(fn,dry=False):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    f=core.SaveFile(core.unpack(raw)); rep=[]
    for blk in ('UnitPool','GameUserData'):
        recs=[u for u in real_records(f,blk) if u.person==MARIA]
        for u in recs:
            items=core.unit_items(f,u); ids=[i.id for i in items]
            if BOW in ids: rep.append((blk,'already has bow')); continue
            k=next((n for n,i in enumerate(items) if i.id in SILVER and not i.magic),None)
            if k is None: rep.append((blk,'NO SILVER SWORD',len(items))); continue
            # locate the entry and overwrite the id in place when it's a plain item
            secs=core.sections(f,u); p=f.payload; at=secs[0]+7
            for i in items[:k]: at+=5+len(i.extra)
            assert p[at] in (0x41,0x61) and struct.unpack_from('<I',p,at+1)[0]==items[k].id
            old=SILVER[items[k].id]
            if p[at]==0x41: struct.pack_into('<I',p,at+1,BOW)
            else:
                items[k]=core.Item(BOW); f=core.SaveFile(core.with_items(f,u,items))
            rep.append((blk,old,'->','Hedagg+3'))
    if not dry: open(path,'wb').write(core.pack(raw,f.payload))
    print(fn,rep,flush=True)
if __name__=='__main__':
    for fn in sys.argv[1:]: run(fn)
