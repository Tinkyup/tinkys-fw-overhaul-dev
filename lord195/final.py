import sys;sys.path.insert(0,'/home/claude/lord195')
from bat2 import *
fn,blk,which=sys.argv[1:4]
store=(lambda f:core.reliquary_store(f)) if which=='reliq' else (lambda f:core.party_store(f))
f=core.SaveFile(core.unpack(open('/home/claude/out175/000/'+fn,'rb').read()))
res,shared=report(f,blk,store)
ok=sum(1 for k,v in res if k in PLAN and v and v!='?' and v[0]==PLAN[k] and v[1])
bad=[(k,v) for k,v in res if k in PLAN and (not v or v=='?' or v[0]!=PLAN[k] or not v[1])]
L=['カイ','ディートリヒ','セオドラ','レダ','ベルトラン','タリムーン','オルヘル','アナトリア']
H={core.id_hash(f'2部クリア_{l}篇'):l for l in L}
fl=sum(1 for fm in core.flag_maps(f) for x in fm.flags if x.hash in H and x.value==1)
print(fn,blk,'planned OK',ok,'/',sum(1 for k,_ in res if k in PLAN),'| not OK',bad,'| shared',shared,'| editor units',len(f.units()),'| Part2-clear lord flags',fl,'/8',flush=True)
