"""p16.blend with the UV-split / shared points of 'Credna • Hood revised' rejoined at their mean, as apply_snug.py
sets them on Credna.blend; saved as credna-snug/p16j.blend (p16.blend itself is kept)."""
import bpy,numpy as np
B='/home/claude/deliver195/native12/credna-chain/'
P7=np.load(B+'p7.npz')['Credna • Hood revised|co']
X=bpy.data.objects['Credna • Hood revised']; P=np.array([v.co for v in X.data.vertices])
pos={}
for i,c in enumerate(P7): pos.setdefault(tuple(np.round(c,6)),[]).append(i)
n=0
for g in pos.values():
    if len(g)>1:
        m=P[g].mean(0)
        for i in g: X.data.vertices[i].co=m
        n+=1
X.data.update(); print('JOINED groups',n)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/deliver195/native12/credna-snug/p16j.blend',relative_remap=False)
