import sys;sys.path.insert(0,'/home/claude/lord195');sys.path.insert(0,'/home/claude/repo/fefw-editor');sys.path.insert(0,'/home/claude/p1rec')
from bat2 import real_records
import fefw_core as core
exec(open('/home/claude/p1rec/uniq_survey.py').read().split("fn=sys.argv[1]")[0])
def run(fn):
    path='/home/claude/out175/000/'+fn; raw=open(path,'rb').read()
    f=core.SaveFile(core.unpack(raw)); rep=[]
    live={h('PID_セオドラ'):h('IID_マハマドゥの槍＋５'),h('PID_エスメラルダ'):h('IID_魔槍グランシーダ＋３')}
    for u in real_records(f,'UnitPool'):
        if u.person in FAM:
            for i in core.unit_items(f,u):
                if i.id in FAM[u.person][2]: live[u.person]=i.id; break
    for blk in ('UnitPool','GameUserData'):
        while True:
            todo=None
            for u in real_records(f,blk):
                if u.person in FAM:
                    items=core.unit_items(f,u)
                    if not any(i.id in FAM[u.person][2] for i in items) and (blk,u.person,getattr(u,'off',None)) not in done:
                        todo=(u,items); break
            if not todo: break
            u,items=todo; p,it,_=FAM[u.person]
            f=core.SaveFile(core.with_items(f,u,items+[core.Item(live.get(u.person,h(it)))])); rep.append((blk[0],p[4:],NM.get(live.get(u.person,h(it)))))
    open(path,'wb').write(core.pack(raw,f.payload)); print(fn,rep,flush=True)
import json
NM={int(k,16):v['jp'] for k,v in json.load(open('/home/claude/repo/fefw-editor/item_ids.json')).items()}
done=set()
run(sys.argv[1])
