"""vsdiff.py ref.log new.log: per frame and view, points seen in new but not in ref that are more than 10 mm from every point
seen in ref (isolated specks, not a shifted edge). Prints a summary and the worst frames."""
import sys,numpy as np
from scipy.spatial import cKDTree
def rd(f):
    D={}
    for l in open(f):
        t=l.split()
        if t[0]!='VS': continue
        D[(t[1],t[2],t[3])]={x.rsplit(':',1)[0]:np.array(x.rsplit(':',1)[1].split(','),float) for x in t[4:]}
    return D
a,b=rd(sys.argv[1]),rd(sys.argv[2]); n=0; frames=set(); pts={}
for k in b:
    if k not in a: continue
    A=a[k]; new=[i for i in b[k] if i not in A]
    if not new: continue
    kd=cKDTree(np.array(list(A.values()))) if A else None
    iso=[i for i in new if kd is None or kd.query(b[k][i])[0]>0.010]
    if iso: frames.add(k[:2]); n+=len(iso); [pts.setdefault(i,[]).append(k) for i in iso]
import os
if os.environ.get('WHERE'): [print('  ',i,pts[i][:6]) for i in sorted(pts,key=lambda i:-len(pts[i]))[:8]]
print(sys.argv[2],'compared',len(set(a)&set(b)),'frame-views; isolated new points',n,'in',len(frames),'frames; points',sorted(pts,key=lambda i:-len(pts[i]))[:15],[len(pts[i]) for i in sorted(pts,key=lambda i:-len(pts[i]))[:15]])
