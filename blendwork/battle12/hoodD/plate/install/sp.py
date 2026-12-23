import numpy as np; from scipy.spatial import cKDTree
f=np.load('final.npz'); c=np.load('cur.npz')
D='Credna • CD_414a_Dress'; R='Credna • Original • CD_006_Dress'; B='Credna • CD_414a_Body'
P=f[D+'|P']; P0=c[D+'|P']; r=f[R+'|P']; b=f[B+'|P']; G=f[D+'|G']; W=f[D+'|W']; GR=f[R+'|G']; WR=f[R+'|W']
kr=cKDTree(r); kb=cKDTree(b)
import sys
for i in map(int,sys.argv[1:]):
    d,j=kr.query(P[i]); print(i,P[i].round(3),'tuck %.1f mm'%(np.linalg.norm(P[i]-P0[i])*1000),'robe %.1f mm (v%d)'%(d*1000,j),'skin %.1f mm'%(kb.query(P[i])[0]*1000))
    print('  installed w',{c[D+'|G'][k]:round(float(c[D+'|W'][i,k]),2) for k in np.flatnonzero(c[D+'|W'][i]>.01)})
    print('  plate w',{G[k]:round(float(W[i,k]),2) for k in np.flatnonzero(W[i]>.01)}); print('  robe w',{GR[k]:round(float(WR[j,k]),2) for k in np.flatnonzero(WR[j]>.01)})
