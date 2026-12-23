import sys,numpy as np,zstandard
sys.path.insert(0,'/home/claude/native12')
from divine import read,path,work
import armour as A
from scipy.spatial import cKDTree
mods=work/(work/'latest.txt').read_text().strip()/'Mods'
x=A.bfres_shapes(read(mods,path('x04','bfres')))[0]
for k in ('004','420a'):
    try: b=A.bfres_shapes(read(mods,path(k,'bfres')))[0]
    except Exception as e: print(k,e); continue
    dd,_=cKDTree(b[1]).query(x[1]); dd2,_=cKDTree(x[1]).query(b[1])
    print('CD_x04 body (%d verts, %d tris) vs CD_%s body (%d verts, %d tris): x04->it median %.5f max %.4f; it->x04 median %.5f max %.4f'%(len(x[1]),len(x[3]),k,len(b[1]),len(b[3]),np.median(dd),dd.max(),np.median(dd2),dd2.max()))
P=x[1]; reg=(P[:,1]>1.1)&(P[:,1]<1.45)&(P[:,2]>0.03)&(np.abs(P[:,0])<0.18)
for k in ('004','420a'):
    b=A.bfres_shapes(read(mods,path(k,'bfres')))[0]
    dd,_=cKDTree(b[1]).query(P[reg]); print('front chest x04 body vertices %d: matched in CD_%s (<0.1 mm) %d'%(reg.sum(),k,(dd<1e-4).sum()))
    Pb=b[1]; rb=(Pb[:,1]>1.1)&(Pb[:,1]<1.45)&(Pb[:,2]>0.03)&(np.abs(Pb[:,0])<0.18); print('   CD_%s has %d body vertices in the front chest'%(k,rb.sum()))
