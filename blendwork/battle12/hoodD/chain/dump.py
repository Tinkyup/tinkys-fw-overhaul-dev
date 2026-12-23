"""Dump vertex positions and weights of the named objects to an npz (argv after --: out.npz names...)."""
import bpy,sys,numpy as np,json
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; R={}
for nm in a[1:]:
    o=bpy.data.objects[nm]
    R[nm+'|co']=np.array([v.co for v in o.data.vertices])
    R[nm+'|w']=np.array(json.dumps([{o.vertex_groups[g.group].name:round(g.weight,6) for g in v.groups if g.weight>0} for v in o.data.vertices]))
    R[nm+'|f']=np.array(json.dumps([list(p.vertices) for p in o.data.polygons]))
np.savez(out,**R); print('DUMPED',out,list(R))
