"""After port.py/norm.py: keep prepare.check_hood's rules. The hood corners seated against the chain and stole stay Jnt_C_Spine2 1.0
(their installed weights), as does the hidden stole top, and the hood's UV-split copies of one point keep one weight set (mean). Idempotent."""
import bpy,sys,numpy as np
sys.path.insert(0,'/home/claude/blendwork/battle12')
src=open('/home/claude/blendwork/battle12/prepare.py').read()
ns={}; exec(src.split('    anchors = ')[1].split('\n    index')[0].join(['anchors = ','']) if False else 'anchors='+src.split('    anchors = ')[1].split('    }')[0]+'}',ns)
exec('spans='+src.split('    spans = ')[1].split('\n')[0],ns)
exec('top='+src.split('    top = ')[1].split('\n')[0],ns)
anchors,spans=ns['anchors']|ns['top'],ns['spans']; ids={i for lo,hi in spans for i in range(lo,hi+1)}
o=bpy.data.objects['Credna • Original • CD_006_Dress']; VG={g.index:g for g in o.vertex_groups}; byname={g.name:g for g in o.vertex_groups}
idx=o.data.attributes['fw_vertex'].data
def W(v): return {VG[g.group].name:g.weight for g in v.groups}
def setw(v,w):
    for g in list(v.groups): VG[g.group].remove([v.index])
    for n,x in w.items(): byname[n].add([v.index],x,'REPLACE')
fixed=0
for s,v in zip(idx,o.data.vertices):
    if s.value in anchors and W(v)!={'Jnt_C_Spine2':1.0}: setw(v,{'Jnt_C_Spine2':1.0}); fixed+=1
seams={}
for s,v in zip(idx,o.data.vertices):
    if s.value in ids: seams.setdefault(tuple(round(c,7) for c in v.co),[]).append(v)
split=0
for p,vs in seams.items():
    ws=[W(v) for v in vs]
    if all(w==ws[0] for w in ws): continue
    if any(w=={'Jnt_C_Spine2':1.0} and idx[v.index].value in anchors for w,v in zip(ws,vs)): m={'Jnt_C_Spine2':1.0}
    else:
        keys=set().union(*ws); m={k:sum(w.get(k,0) for w in ws)/len(ws) for k in keys}
        top=sorted(m.items(),key=lambda t:-t[1])[:4]; t=sum(x for _,x in top); m={k:x/t for k,x in top if x>0}
    for v in vs: setw(v,m)
    split+=1
print('ANCHOR restored',fixed,'split points merged',split,'hood points',len(seams))
if fixed or split: bpy.ops.wm.save_mainfile(); print('ANCHOR saved')
