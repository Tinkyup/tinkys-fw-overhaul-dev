import bpy,numpy as np
H='/home/claude/deliver195/native12/credna-hood/blender/'
L=np.load(H+'hood_comp.npy'); Og=np.load(H+'hood_orig.npz')['orig']; C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
N=bpy.data.objects['Credna • Hood revised']; X=bpy.data.objects['Credna • Original • CD_006_Dress']
P=np.array([v.co for v in N.data.vertices]); PX=np.array([v.co for v in X.data.vertices]); V=Og@C.T
def ln(A): A=A-A.mean(0); u=np.linalg.svd(A,full_matrices=False)[2][0]; return np.ptp(A@u)
for k in (104,106,58,59,61,63,21,23):
    m=L==k; print('tassel piece %d length along its axis: original %.4f  installed %.4f  this file %.4f'%(k,ln(V[m]),ln(PX[m]),ln(P[m])))
