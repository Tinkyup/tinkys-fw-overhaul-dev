"""After port.py: scale the weights of the ported vertices to sum to 1 (dropping weights under 1e-5 left sums short). Idempotent."""
import bpy
n=0
for name in ('Credna • Original • CD_006_Dress','Credna • CD_414a_Dress'):
    o=bpy.data.objects[name]; G={g.index:g for g in o.vertex_groups}; k=0; worst=0
    for v in o.data.vertices:
        s=sum(g.weight for g in v.groups)
        if s>0 and abs(s-1)>1e-7:
            worst=max(worst,abs(s-1)); ws=[(g.group,g.weight/s) for g in v.groups]
            for gi,w in ws: G[gi].add([v.index],w,'REPLACE')
            k+=1
    print('NORM',name,'vertices',k,'worst sum error %.2e'%worst); n+=k
if n: bpy.ops.wm.save_mainfile(); print('NORM saved')
