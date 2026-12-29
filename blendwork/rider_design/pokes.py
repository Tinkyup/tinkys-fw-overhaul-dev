# pokes.py MODELS_DIR 029y ...: small patches of skin, or of one cloth, that come through another on the legs (0.18 to 0.80 m, outermost surface on rays every 3 mm and 4 degrees), more than the game's own model has. Needs the environment of tview.py
import sys,os
import thighs as T
from thighs import *
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
T.Y=np.arange(.1801,.80,.003);T.AN=np.arange(0,360,4.);T.D=np.c_[np.sin(np.radians(T.AN)),np.cos(np.radians(T.AN))]
def patches(m,path):
    n=Body(m,path);n.prep();V,F=n.V,n.F;s_=np.concatenate([np.full(len(f),i) for i,(k,P,f,a) in enumerate(n.sh)]);sk=np.array(['Body' in k for k,*_ in n.sh])[s_]
    vs=np.zeros(len(V));vs[F.ravel()]=np.repeat(s_,3);ix=np.unique(np.c_[V.round(5),vs],axis=0,return_inverse=True)[1].ravel();f=ix[F];l=connected_components(coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(ix.max()+1,)*2),False)[1][f[:,0]];l=np.where(sk,-1,l)
    J=n.W0[[n.ix['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]][:,:3,3];out=[]
    for s in(1,-1):
        b=(V[F].mean(1)[:,0]*s>-.04)&(V[F][:,:,1].max(1)>.15)&(V[F][:,:,1].min(1)<.82);u=np.unique(l[b]);R=np.stack([T.rays(V,F[b&(l==k)],J,s) for k in u]);w=np.where(R.max(0)>0,u[R.argmax(0)],-9);far=R.max(0)
        for k in u:
            g=np.c_[w==k,w==k];L,c=label(g);h=len(T.AN);seen=set()
            for j in range(1,c+1):
                y,a=np.nonzero(L==j);z=(y.min(),a.min()%h)
                if z in seen or len(y)<3:continue
                seen.add(z)
                # small, and what lies round it is one other piece, close by: a patch that comes through, not an opening of the pattern
                area=sum(far[p,q%h]*np.radians(4)*.003 for p,q in zip(y,a))*1e4
                if area<6 and (a.max()-a.min())<h*.7:
                    ring=[w[p+dp,(q+dq)%h] for p,q in zip(y,a) for dp,dq in((1,0),(-1,0),(0,1),(0,-1)) if 0<=p+dp<len(w) and w[p+dp,(q+dq)%h]!=k];x=[far[y,a%h].mean()]
                    if ring and max(np.bincount(np.array(ring)+9))>.8*len(ring):out.append(('LR'[s<0],'skin' if k<0 else 'cloth',round(float(area),1),round(float(T.Y[y].mean()),2),int(T.AN[int(a.mean())%h])))
    return out
if __name__=='__main__':
    for i in A:
        m='CD_'+i;a=patches(m,f'{O}/{m}.zst');b=patches(m,None);new=[x for x in a if not any(y[0]==x[0] and y[1]==x[1] and abs(y[3]-x[3])<.02 and abs(y[4]-x[4])<15 for y in b)]
        print(i,'new %d (own model %d)'%(len(new),len(b)),new,flush=True)
