# thighs.py MODELS_DIR 029y ...: holes in the legs of designed outfits. From the axis of each leg, every 1 cm of height (0.20 to 0.80 m) and every 10 degrees: is there a surface that faces outwards, no more than 12 mm inside the body type's skin?
# open: none at all (seen through); underskirt: only cloth that does not move with the leg. V=1: the game's own model. Needs the environment of tview.py
import sys,os;O,*A=sys.argv[1:];O=os.path.abspath(O);sys.argv=['x','/tmp/x'];R=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[R];os.chdir(R)
from kit import *
import re
from rideredit import Body
H0,DY,NY=.20,.01,60   # knee .44 to .84
u=np.stack(np.meshgrid(*[np.arange(13)]*2),-1).reshape(-1,2)/12.;u=u[u.sum(1)<=1];u=np.c_[u,1-u.sum(1)]
def samp(V,f):return np.einsum('ij,fjk->fik',u,V[f])
def grid(V,f,J,side):
    G=np.zeros((NY,36))
    T=V[f];k=(T[:,:,1].max(1)>H0-.02)&(T[:,:,1].min(1)<H0+NY*DY+.02);f=f[k];n=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]])
    X=samp(V,f);X=X*[side,1,1];cx=np.interp(X[...,1],J[:,1],J[:,0]);cz=np.interp(X[...,1],J[:,1],J[:,2]);x=X[...,0]-cx;z=X[...,2]-cz;r=np.hypot(x,z)
    o=(n[:,0]*side)[:,None]*x+n[:,2][:,None]*z   # the side that looks outwards: the game does not draw the other
    a=(np.degrees(np.arctan2(x,z))%360/10).astype(int)%36;y=np.floor((X[...,1]-H0)/DY).astype(int);k=(y>=0)&(y<NY)&(r<.2)&(o>0)
    np.maximum.at(G,(y[k],a[k]),r[k]);return G
for i in A:
    m='CD_'+i;n=Body(m,f'{O}/{m}.zst') if os.path.exists(f'{O}/{m}.zst') and not os.environ.get('V') else Body(m);n.prep();V=n.V;F=n.F
    nm=np.array([bool(re.search(r'(Leg\d|Knee|Foot|Toe|Hip$)',k)) and 'Cloth' not in k for k in n.name]);W=(n.Wt*nm[n.sl[n.I]]).sum(1);leg=F[(W[F]>.35).all(1)]
    J=n.W0[[n.ix['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]][:,:3,3];y=H0+DY*(np.arange(NY)+.5);out=[]
    for s,nme in((1,'L'),(-1,'R')):
        g=grid(V,leg,J,s);all_=grid(V,F,J,s);S=np.stack([skin(KIND.get(m,os.environ.get('K','F2')),np.minimum(y,.80),np.full(NY,a*10+5.)) for a in range(36)],1)
        no=g<S-.012;none=all_<S-.012
        for t,b in(('open',none),('underskirt',no&~none)):
            hi=b.sum(1);out.append('%s %s %d'%(nme,t,b.sum())+(' y %.2f..%.2f dir %s'%(y[np.flatnonzero(hi).min()],y[np.flatnonzero(hi).max()],','.join('%d'%(q*10) for q in np.flatnonzero(b.any(0)))) if hi.any() else ''))
    print(i,KIND.get(m,os.environ.get('K','F2')),'|',' | '.join(out),flush=True)
