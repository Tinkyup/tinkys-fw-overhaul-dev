import sys,struct;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor')
from bat2 import real_records
import fefw_core as core
h=core.id_hash
NUZ=h('PID_ヌッツォ'); ADD=[('IID_邪剣フラガラッハ','Fragarach'),('IID_闇剣エンジュラ','Dark Angela')]
def run(fn):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    try: f=core.SaveFile(core.unpack(raw))
    except Exception as e: print(fn,'skip',e); return
    rep=[]
    for blk in ('UnitPool','GameUserData'):
        while True:
            recs=[u for u in real_records(f,blk) if u.person==NUZ]
            todo=None
            for u in recs:
                items=core.unit_items(f,u); ids={i.id for i in items}
                miss=[(iid,nm) for iid,nm in ADD if h(iid) not in ids]
                if miss: todo=(u,items,miss); break
            if not todo: break
            u,items,miss=todo
            nrm=[i for i in items if not i.magic]; mg=[i for i in items if i.magic]
            new=nrm+[core.Item(h(iid)) for iid,_ in miss]+mg
            f=core.SaveFile(core.with_items(f,u,new)); rep.append((blk,len(nrm),'+',[nm for _,nm in miss]))
    core.SaveTree.read(f.payload); f.units()
    open(path,'wb').write(core.pack(raw,f.payload))
    print(fn,rep or 'no Nuzzuo',flush=True)
for fn in sys.argv[1:]: run(fn)
