import numpy as np
a,b,c=np.load('port2.npz'),np.load('S15.npz'),np.load('cur.npz')
def D(z,k): return {g:z[k+'|W'][:,i] for i,g in enumerate(z[k+'|G'])}
for n,m in (('Credna • Original • CD_006_Dress','Credna • Hood revised'),('Credna • CD_414a_Dress',)*2,('Credna • CD_414a_Body',)*2,('Credna • CD_414a_Keep',)*2,('Credna • CD_414a_Add',)*2):
    A,B,C_=D(a,n),D(b,m),D(c,n); zz=np.zeros(len(a[n+'|P']))
    wch=np.max([np.abs(A.get(g,zz)-C_.get(g,zz)) for g in set(A)|set(C_)],0)
    print(n,'port vs study: pos %.1e'%np.abs(a[n+'|P']-b[m+'|P']).max(),'weight %.1e'%max(np.abs(A.get(g,zz)-B.get(g,zz)).max() for g in set(A)|set(B)),'| vs before: verts moved',int((np.abs(a[n+'|P']-c[n+'|P']).max(1)>1e-6).sum()),'weights changed',int((wch>1e-5).sum()))
