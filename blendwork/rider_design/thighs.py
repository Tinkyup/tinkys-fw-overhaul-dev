# thighs.py MODELS_DIR 029y ...: holes in the legs of designed outfits. True rays from the axis of each leg, every 5 mm of height (0.15 to 0.84 m) and every 5 degrees: is there a surface that faces outwards, no more than 12 mm inside the body type's skin?
# open: none at all (seen through); underskirt: only cloth that does not move with the leg; new: so in the rider version and not in the game's own model. Needs the environment of tview.py
import sys,os;O,*A=sys.argv[1:];O=os.path.abspath(O);sys.argv=['x','/tmp/x'];R=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[R];os.chdir(R)
from kit import *
import re
from rideredit import Body
Y=np.arange(.1501,.84,.005);AN=np.arange(0,360,5.);D=np.c_[np.sin(np.radians(AN)),np.cos(np.radians(AN))]
def rays(V,f,J,side):
    """farthest outward surface on each ray"""
    G=np.zeros((len(Y),len(AN)));V=V*[side,1,1];T=V[f];T=T if side>0 else T[:,::-1];lo,hi=T[:,:,1].min(1),T[:,:,1].max(1);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,[0,2]]
    for i,y in enumerate(Y):
        k=np.flatnonzero((lo<y)&(hi>y))
        if not len(k):continue
        t=T[k];d=t[:,:,1]-y;c=np.array([np.interp(y,J[:,1],J[:,0]),np.interp(y,J[:,1],J[:,2])]);p=np.full((len(k),2,2),np.nan);n=np.zeros(len(k),int)
        for a,b in((0,1),(1,2),(2,0)):
            h=np.flatnonzero(d[:,a]*d[:,b]<0)
            w=(d[h,a]/(d[h,a]-d[h,b]))[:,None];q=t[h,a]+(t[h,b]-t[h,a])*w;j=np.minimum(n[h],1);p[h,j]=q[:,[0,2]]-c;n[h]+=1
        p0,e=p[:,0],p[:,1]-p[:,0]   # p0+s*e = r*D
        den=e[:,0,None]*D[:,1]-e[:,1,None]*D[:,0];den=np.where(np.abs(den)<1e-12,np.nan,den)
        s=-(p0[:,0,None]*D[:,1]-p0[:,1,None]*D[:,0])/den;r=(p0[:,0,None]+s*e[:,0,None])*D[:,0]+(p0[:,1,None]+s*e[:,1,None])*D[:,1]
        r=np.where((s>=-.01)&(s<=1.01)&(N[k]@D.T>0)&(r<.25),r,0);G[i]=np.nan_to_num(r).max(0)
    return G
def look(m,own):
    p=f'{O}/{m}.zst';n=Body(m) if own else Body(m,p);n.prep();V=n.V;F=n.F
    nm=np.array([bool(re.search(r'(Leg\d|Knee|Foot|Toe|Hip$)',k)) and 'Cloth' not in k for k in n.name]);W=(n.Wt*nm[n.sl[n.I]]).sum(1);leg=F[(W[F]>.35).all(1)]
    J=n.W0[[n.ix['Jnt_L_'+k] for k in('Foot','Leg2','Leg1')]][:,:3,3];r=[]
    for s in(1,-1):
        S=np.stack([skin(KIND.get(m,os.environ.get('K','F2')),np.minimum(Y,.80),np.full(len(Y),a)) for a in AN],1);no=rays(V,leg,J,s)<S-.012;none=rays(V,F,J,s)<S-.012;r.append((none,no&~none))
    return r
def tell(b):
    h,d=b.any(1),b.any(0);return '%d'%b.sum()+(' (%.2f..%.2f m, %s)'%(Y[h].min(),Y[h].max(),','.join('%d'%q for q in AN[d])) if b.any() else '')
if __name__=='__main__':
    for i in A:
        m='CD_'+i;a,b=look(m,False),look(m,True)
        for s,n in enumerate('LR'):
            o,u=a[s];vo,vu=b[s];print(i,n,'| new open',tell(o&~vo),'| new underskirt',tell(u&~vu&~vo),'| open in both %d'%(o&vo).sum(),flush=True)
