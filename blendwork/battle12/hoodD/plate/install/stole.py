"""After side2.py: robe vertices outside the hood (the stole/banner hanging under it, i.e. fw_vertex not in prepare.check_hood's
hood spans) go back to their installed weights. mkhood.py had reweighted some of them toward the plate under them, and the banner
then sat a hair behind the plate face over it (white specks on the purple banner at 999MA_W3_Charge 25, robe vertices 996-1001).
Weights from credna-plate/cur.npz. Env OUT or saves in place. Idempotent (fw_stole_back)."""
import bpy,numpy as np,os
src=open('/home/claude/blendwork/battle12/prepare.py').read(); ns={}
exec('spans='+src.split('    spans = ')[1].split('\n')[0],ns); ids={i for lo,hi in ns['spans'] for i in range(lo,hi+1)}
O=bpy.data.objects; d=O['Credna • Hood revised'] if 'Credna • Hood revised' in O else O['Credna • Original • CD_006_Dress']
if d.get('fw_stole_back'): print('STOLE already'); raise SystemExit
n='Credna • Original • CD_006_Dress'; c=np.load('/home/claude/deliver195/native12/credna-plate/cur.npz'); G=list(c[n+'|G']); W=c[n+'|W']
fv=d.data.attributes['fw_vertex'].data if 'fw_vertex' in d.data.attributes else None
DG={g.name:g for g in d.vertex_groups}; k=0; outside=0
for v in d.data.vertices:
    if fv is None: raise SystemExit('no fw_vertex')
    if fv[v.index].value in ids: continue
    outside+=1
    own={d.vertex_groups[g.group].name:g.weight for g in v.groups}; old={G[j]:float(W[v.index,j]) for j in np.flatnonzero(W[v.index]>1e-5)}
    if set(own)==set(old) and all(abs(own[q]-old[q])<1e-6 for q in old): continue
    for g in list(v.groups): d.vertex_groups[g.group].remove([v.index])
    s=sum(old.values())
    for q,x in old.items():
        if q not in DG: DG[q]=d.vertex_groups.new(name=q)
        DG[q].add([v.index],x/s,'REPLACE')
    k+=1
d['fw_stole_back']=k; print('STOLE restored',k,'of',outside,'robe vertices outside the hood')
if os.environ.get('OUT'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUT'])
else: bpy.ops.wm.save_mainfile()
