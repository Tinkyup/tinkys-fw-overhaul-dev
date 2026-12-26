"""legbones.py DIR CD... : what lies on the leg has to hang on the leg's bones. CD_129 and CD_131 hung on the hip's side joint down to the knee: standing they looked right, in the saddle the thigh lay too high and the knee was pinched"""
import sys,numpy as np
from rideredit import Edit
from legfit import axis
from multiprocessing import Pool
def share(q,v,names):
    b=q['bone'][q['I'][v]].astype(str);return (q['W'][v]*np.any([np.char.find(b,x)>=0 for x in names],0)).sum(1)
def go(c):
    e=Edit(c,f'{sys.argv[1]}/{c}.zst');r=[]
    for n,q in e.sh.items():
        if 'hadow' in n or 'Gradation' in n:continue
        F=e.faces(n,0);v=np.unique(F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])]);P=q["P0"]
        if not len(v):continue
        ax=np.array([axis(e,y) for y in P[v,1]]);v=v[np.hypot(np.abs(P[v,0])-ax[:,0],P[v,2]-ax[:,1])<.10]
        for what,lo,hi,names in(('thigh',.60,.76,('_Leg1','_Knee')),('shin',.18,.44,('_Leg2','_Knee','_Foot'))):
            k=v[(P[v,1]>lo)&(P[v,1]<hi)]
            if len(k):s=share(q,k,names);b=k[s<.6]
            else:continue
            if len(b)>8:x=q['bone'][q['I'][b,q['W'][b].argmax(1)]];u,m=np.unique(x,return_counts=True);r.append((n[len(c)+1:][:8],what,len(b),len(k),str(u[m.argmax()])))
    return c,r
if __name__=='__main__':
    with Pool(3) as p:
        for c,r in p.imap(go,sys.argv[2:]):
            if r:print(c,r)
