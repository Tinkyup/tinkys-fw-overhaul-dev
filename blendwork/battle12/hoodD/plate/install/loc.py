import numpy as np; from scipy.spatial import cKDTree
z=np.load('final.npz'); b=z['Credna • CD_414a_Body|P']; d=z['Credna • CD_414a_Dress|P']; r=z['Credna • Original • CD_006_Dress|P']
p=b[1707]; print('Body 1707 at',p.round(3),'nearest plate %.1f mm'%(cKDTree(d).query(p)[0]*1000),'nearest hood %.1f mm'%(cKDTree(r).query(p)[0]*1000))
W=z['Credna • CD_414a_Body|W']; G=z['Credna • CD_414a_Body|G']; print({G[j]:round(float(W[1707,j]),3) for j in np.flatnonzero(W[1707])})
i=cKDTree(r).query(p)[1]; W=z['Credna • Original • CD_006_Dress|W']; G=z['Credna • Original • CD_006_Dress|G']; print('hood',i,r[i].round(3),{G[j]:round(float(W[i,j]),3) for j in np.flatnonzero(W[i])})
a=np.load('p21.npz'); W2=a['Credna • Hood revised|W']; G2=a['Credna • Hood revised|G']; print('p21 hood',{G2[j]:round(float(W2[i,j]),3) for j in np.flatnonzero(W2[i])})
