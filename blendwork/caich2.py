import sys; sys.path[:0]=['/mnt/c/Users/cheng/AppData/Local/Temp','/home/claude/blendwork']
from gx import *
import numpy as np, collections
b=Body('X','/home/claude/out143/04007EF01F8AE000/Mods/romfs/Character/CD/017q/CD_017q.bfres.zst'); mn=b.main()
for (n,p,t,i,w),m in zip(b.sh,mn):
    if 'Dress' not in n: continue
    G=collections.defaultdict(list)
    for v,bn in zip(p,m):
        if v[1]<0.95 and v[2]>-0.08 and abs(v[0])>0.08: G[bn].append(v)
    for k in sorted(G): a=np.array(G[k]); print(n[-12:],k,len(a),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max(),a[:,2].min(),a[:,2].max()))
