import sys; sys.path[:0]=['/mnt/c/Users/cheng/AppData/Local/Temp','/home/claude/blendwork']
from gx import *
import numpy as np, collections
for path in (VA('CD_017y'), '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/017q/CD_017q.bfres.zst'):
    b=Body('X',path); mn=b.main(); print(path[-20:])
    for (n,p,t,i,w),m in zip(b.sh,mn):
        if 'Dress' not in n: continue
        G=collections.defaultdict(list)
        for v,bn in zip(p,m):
            if '__Sk_' in bn: G[bn.split('__')[1][:5]].append(v)
        for k in sorted(G):
            a=np.array(G[k]); print(' ',n[-20:],k,len(a),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max(),a[:,2].min(),a[:,2].max()))
