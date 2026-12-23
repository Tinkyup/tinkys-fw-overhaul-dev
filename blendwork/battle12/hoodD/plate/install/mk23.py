"""p22.blend = credna-snug/p21.blend with the hood and back-plate weights as now in Credna.blend (after norm.py, anchor.py)."""
import bpy,numpy as np
z=np.load('/home/claude/deliver195/native12/credna-plate/try.npz')
for dst,src in (('Credna • Hood revised','Credna • Original • CD_006_Dress'),('Credna • CD_414a_Dress','Credna • CD_414a_Dress'),('Credna • CD_414a_Body','Credna • CD_414a_Body')):
    o=bpy.data.objects[dst]; P=z[src+'|P']; G=list(z[src+'|G']); M=z[src+'|W']
    assert np.abs(np.array([v.co[:] for v in o.data.vertices])-P).max()<1e-6
    for g in G:
        if g not in o.vertex_groups: o.vertex_groups.new(name=g)
    VG={g.name:g for g in o.vertex_groups}
    for v in o.data.vertices:
        for g in list(v.groups): o.vertex_groups[g.group].remove([v.index])
    for j,g in enumerate(G):
        for i in np.flatnonzero(M[:,j]>0): VG[g].add([int(i)],float(M[i,j]),'REPLACE')
    print('MK22',dst)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/deliver195/native12/credna-snug/p23.blend')
