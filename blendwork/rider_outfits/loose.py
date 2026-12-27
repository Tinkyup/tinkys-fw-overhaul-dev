"""Small pieces that touch the outfit on the normal model and hang free on the rider version: a bead or a tassel whose cloth went with the riding slit (owner, 2026-12-25: "NO FLOATING DETACHED ACCESSOTIES").
drop() takes those in front of the legs away; python3 loose.py MODELS_DIR CD_... lists all of them"""
import sys
import numpy as np
from scipy.spatial import cKDTree
g=np.array([(a,b,3-a-b) for a in range(4) for b in range(4-a)])/3
def cl(e,o,ID):
    S=[];I=[]
    for n,q in o.sh.items():
        if 'hadow' in n:continue
        P=e.sh[n]['P0'];pc=o.pieces(n);f=e.faces(n,0);f=f[e.kept(n,0)];L=len(q['P0']) if 'Body' in n else min(len(pc),len(q['P0']));new=(f>=L).any(1)
        i=np.where(new,-1,0 if 'Body' in n else pc[np.minimum(f[:,0],len(pc)-1)]);i=np.array([ID.setdefault((n[len(o.m)+1:],int(x)),len(ID)) for x in i]);S.append(np.einsum('ij,fjk->fik',g,P[f]).reshape(-1,3));I.append(np.repeat(i,len(g)))
    return np.concatenate(S),np.concatenate(I)
def free(S,I,n,eps=.012):   # pieces not joined to a large one
    c=np.bincount(I,minlength=n);sz=np.array([np.ptp(S[I==i],axis=0).max() if c[i] else 0 for i in range(n)]);done=sz>=.2;todo=(sz>0)&~done
    T=cKDTree(S);J={i:np.unique(I[np.concatenate(T.query_ball_point(S[I==i][::max(1,c[i]//400)],eps)).astype(int)]) for i in np.flatnonzero(todo)}
    while True:
        k=[i for i in np.flatnonzero(todo) if done[J[i]].any()]
        if not k:break
        done[k]=True;todo[k]=False
    return todo
def find(m,path):
    from rideredit import Edit
    ID={};o=Edit(m);e=Edit(m,path);a=cl(o,o,ID);b=cl(e,o,ID);n=len(ID);w,z=free(*a,n),free(*b,n);nm=list(ID)
    return e,o,[(m+'_'+nm[i][0],nm[i][1],b[0][b[1]==i].mean(0),round(float(np.ptp(b[0][b[1]==i],axis=0).max()),3)) for i in np.flatnonzero(z&~w)]
def drop(m,path):
    e,o,r=find(m,path);r=[(n,i) for n,i,c,_ in r if i>=0 and c[2]>.0 and c[1]<.80]
    if not r:return
    for n in {n for n,_ in r}:
        pc=o.pieces(n);ids=[i for a,i in r if a==n]
        for l in range(len(e.S[n][2])):
            f=e.faces(n,l);e.lose(n,l,np.isin(np.r_[pc,np.full(max(int(f.max())+1-len(pc),0),-1)],ids)[f].all(1))
    e.save(path);print(m,'hung free, gone',[(n[len(m)+1:],i) for n,i in r])
def show(x):
    m,p=x;return m,[(n[len(m)+1:][:12],i,c.round(2).tolist(),s) for n,i,c,s in find(m,p)[2]]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for m,r in p.imap(show,[(m,'%s/%s.zst'%(sys.argv[1],m)) for m in sys.argv[2:]]):print(m,len(r),r or '',flush=True)
