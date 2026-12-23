import bpy,numpy as np,sys
out=sys.argv[sys.argv.index('--')+1]; R={}
for o in bpy.data.objects:
    if o.type!='MESH' or not o.name.startswith('Credna'): continue
    n=o.name
    P=np.array([v.co[:] for v in o.data.vertices]); G=[g.name for g in o.vertex_groups]; W=np.zeros((len(P),len(G)),'f')
    for v in o.data.vertices:
        for g in v.groups: W[v.index,g.group]=g.weight
    R[n+'|P']=P; R[n+'|W']=W; R[n+'|G']=np.array(G)
np.savez(out,**R); print('DUMP',out,sorted({k.split('|')[0] for k in R}))
