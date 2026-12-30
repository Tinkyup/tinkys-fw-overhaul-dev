# solid.py MODELS_DIR 133 ...: can one look through the body? Hips and thighs, seated (CD_286, three clips) and standing, from 12 directions and 3 pitches: wherever the core of the body (hips 5.5 cm, thighs 3.5 cm round the bones) lies in the picture, a surface that faces the viewer has to be in front of it, as the game draws no back faces.
# Prints cm2 of see-through and the worst view; own: the same for the game's own model, standing. Mounts are left out. MODELS_DIR '-': the game's own only
import sys,os;O,*A=sys.argv[1:];O=os.path.abspath(O);HERE=os.path.dirname(os.path.abspath(__file__));os.environ['NOTUNE']='1';sys.path[:0]=[HERE];sys.argv=['x','/tmp/x']
from view import *
SC=250.;N_=180
AZ=(0,20,-20,45,-45,70,-70,110,-110,150,-150,180);PI=(-25,-5,15)
@njit(cache=True)
def depth(Q,F,skip,z,sc):
    H,Wd=z.shape
    for t in range(len(F)):
        if skip[t]:continue
        i,j,k=F[t];x0,y0,z0=Q[i];x1,y1,z1=Q[j];x2,y2,z2=Q[k];x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H/2-y0*sc;y1=H/2-y1*sc;y2=H/2-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if den>-1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                q=a*z0+b*z1+c*z2
                if q>z[y,x]:z[y,x]=q
def core(P):   # spheres along the bones: centres and radii
    L=[(P['Jnt_L_Leg1'],P['Jnt_R_Leg1'],.055)]+[(P[f'Jnt_{s}_Leg1'],P[f'Jnt_{s}_Leg2'],.035) for s in 'LR'];c=[];r=[]
    for a,b,q in L:
        t=np.linspace(0,1 if q>.05 else .9,40)[:,None];c.append(a+(b-a)*t);r+=[q]*40
    return np.concatenate(c),np.array(r)
def poses(b,m,own):
    cap=[];sk=b.skin
    def f(W):cap.append(W);return sk(W)
    b.skin=f;out=[]
    for how in(['stand'] if own else ['stand','IdleLoop','RunLoop','AttackC']):
        cap.clear();V=(stand(b) if how=='stand' else ride(b,m,'CD_286',how,.35))[0];W=cap[-1];W=W[0] if W.ndim==4 else W;off=(V-sk(W)).mean(0);out.append((how,V,{k:W[b.ix[k]][:3,3]+off for k in('Jnt_L_Leg1','Jnt_R_Leg1','Jnt_L_Leg2','Jnt_R_Leg2')}))
    return out
yy,xx=np.mgrid[:N_,:N_];X_=(xx-N_/2)/SC;Y_=(N_/2-yy)/SC
def opened(b,V,P,keep=False):
    C,r=core(P);ctr=(P['Jnt_L_Leg1']+P['Jnt_R_Leg1'])/2+[0,-.05,.08];res=[]
    for a in AZ:
        for p in PI:
            R=rot(a,p).T;z=np.full((N_,N_),-9.);depth(np.ascontiguousarray((V-ctr)@R),b.F.astype(np.int64),b.mat==-2,z,SC);Q=(C-ctr)@R;k=np.full((N_,N_),-9.)
            for (x,y,d),q in zip(Q,r):h=q*q-(X_-x)**2-(Y_-y)**2;g=h>0;k[g]=np.maximum(k[g],d+np.sqrt(h[g]))
            o=(k>-8)&(z<k-.03);res.append((o.sum()/SC**2*1e4,a,p,o if keep else None))
    return res
if __name__=='__main__':
    for i in A:
        m='CD_'+i;l=[]
        for own in((True,) if O.endswith('/-') else (False,True)):
            b=outfit(m,None if own else f'{O}/{m}.zst')
            for how,V,P in poses(b,m,own):
                R=opened(b,V,P);w=max(R,key=lambda x:x[0]);l.append('%s%s %.1f/%d views'%('own ' if own else '',how,w[0],sum(x[0]>.5 for x in R))+(' worst %d,%d'%w[1:3] if w[0]>.5 else ''))
        print(i,' | '.join(l),flush=True)
