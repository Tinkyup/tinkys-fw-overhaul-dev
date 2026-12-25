"""python3 vis.py MD OUT.json CLIP bodies|all : every place where mount shows through an outfit (hole) or a bit of outfit comes out of the mount (island), and lines where cloth goes into the mount (line). ARMS, FR (shares of the clip)"""
import sys,os,json;MDx,OUT,CN=sys.argv[1:4];Bz=sys.argv[4:]
if Bz==['all']:Bz=open('/tmp/w/all101').read().split()
sys.argv=['x','/tmp/x'];os.environ['MD']=MDx;exec(open('/tmp/wd/aud3.py').read().split("if __name__")[0])
from numba import njit
from scipy import ndimage as nd
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
FR=[float(x) for x in os.environ.get('FR','.1,.6').split(',')]
SC=250;HH=330;WW=330
VW=[(180,22),(145,16),(215,16),(100,12),(-100,12),(180,50),(45,14),(-45,14),(0,18)]
@njit(cache=True)
def idras(Q,F,off,H,Wd,sc,zb,idb):
    for t in range(len(F)):
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H*.5-y0*sc;y1=H*.5-y1*sc;y2=H*.5-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:zb[y,x]=z;idb[y,x]=t+off
def sheets(b):
    _,ix=np.unique(b.V.round(5),axis=0,return_inverse=True);ix=ix.ravel();F=b.F
    c=connected_components(sp.coo_matrix((np.ones(2*len(F)),(np.r_[ix[F[:,0]],ix[F[:,1]]],np.r_[ix[F[:,1]],ix[F[:,2]]])),shape=(ix.max()+1,)*2))[1][ix]
    sh=np.zeros(len(b.V),int);o=0
    for k,x in enumerate(b.sh):sh[o:o+len(x[1])]=k;o+=len(x[1])
    bn=np.array(b.name)[b.sl];W=lambda t:(b.Wt*np.array([any(u in q for u in t) for q in bn])[b.I]).sum(1)
    leg=W(('Leg','Knee','Foot','Toe'));arm=W(('Finger','Hand','Arm2'))
    body=np.array(['_Body' in x[0] for x in b.sh])[sh]
    soft=(body|(leg>.55)|(arm>.5))   # legs, skin, hands: sitting and holding
    return c[F[:,0]],soft[F].all(1),sh
def describe(b,c,t,V):
    v=np.unique(b.F[c==t]);P=b.V[v];i=b.I[v,b.Wt[v].argmax(1)];q=np.bincount(i).argmax();return dict(n=len(v),lo=P.min(0).round(2).tolist(),hi=P.max(0).round(2).tolist(),bone=str(np.array(b.name)[b.sl][q]))
MC={}
def look(b,V,mount,ctr,c,soft,res,key,cache=False):
    Vm,Fm=mount;n=len(b.F);k8=nd.generate_binary_structure(2,2)
    for vi,(yaw,pit) in enumerate(VW):
        R=rot(yaw,pit).T;q=(id(Vm),vi)
        if q not in MC:
            zb=np.full((HH,WW),-1e9);ib=np.full((HH,WW),-1);idras(np.ascontiguousarray((Vm-ctr)@R),Fm,n,HH,WW,SC,zb,ib)
            if cache:MC[q]=(zb,ib)
        else:zb,ib=MC[q]
        zb=zb.copy();ib=ib.copy();idras(np.ascontiguousarray((V-ctr)@R),b.F,0,HH,WW,SC,zb,ib)
        o=np.where(ib<0,0,np.where(ib<n,1,2))
        # contact between neighbours
        con=np.zeros_like(o,bool);nb1=np.zeros_like(o,bool)
        for d in((0,1),(1,0)):
            a=(slice(0,HH-d[0]),slice(0,WW-d[1]));e=(slice(d[0],HH),slice(d[1],WW))
            m=(o[a]!=o[e])&(o[a]>0)&(o[e]>0);t=m&(abs(zb[a]-zb[e])<.014);con[a]|=t;con[e]|=t;nb1[a]|=m;nb1[e]|=m
        # holes: mount seen through the outfit
        l,nn=nd.label(o==2,k8)
        for i,s in enumerate(nd.find_objects(l),1):
            m=l[s]==i;ar=int(m.sum())
            if ar<2 or ar>2500:continue
            s2=tuple(slice(max(0,x.start-1),x.stop+1) for x in s);m=l[s2]==i;ring=nd.binary_dilation(m,k8)&~m;ro=o[s2][ring];
            if (ro==1).mean()<.97:continue
            edge=con[s2]&m;ed=m&~nd.binary_erosion(m)
            if edge.sum()<.35*ed.sum():continue
            ti=ib[s2][ring];ti=ti[(ti>=0)&(ti<n)]
            if soft[ti].mean()>.5:continue
            t=int(np.bincount(c[ti[~soft[ti]]]).argmax());y,x=np.argwhere(l==i).mean(0)
            res.append((key,'hole',vi,ar,t,int(x),int(y)))
        l,nn=nd.label(o==1,k8);sz=np.bincount(l.ravel());sz[0]=0;main=sz.argmax()
        for i,s in enumerate(nd.find_objects(l),1):
            if i==main:continue
            m=l[s]==i;ar=int(m.sum())
            if ar<2 or ar>4000:continue
            s2=tuple(slice(max(0,x.start-1),x.stop+1) for x in s);m=l[s2]==i;ed=m&~nd.binary_erosion(m,k8);edge=con[s2]&m
            if edge.sum()<.3*ed.sum():continue
            ti=ib[s2][m]
            if soft[ti].mean()>.5:continue
            t=int(np.bincount(c[ti[~soft[ti]]]).argmax());y,x=np.argwhere(l==i).mean(0)
            res.append((key,'island',vi,ar,t,int(x),int(y)))
        cc=con&(o==1);ti=ib[cc];ti=ti[~soft[ti]]
        for t,k in zip(*np.unique(c[ti],return_counts=True)):
            if k>=4:res.append((key,'line',vi,int(k),int(t),0,0))
def f(a):
    m,arm=a
    try:
        b=rider(m,f'{MDx}/{m}.zst' if os.path.exists(f'{MDx}/{m}.zst') else None);c,soft,sh=sheets(b);res=[]
        if arm not in tview.OTHER and (m,arm) not in P:return m,arm,[],{}
        tview.TUNE_FOR=T1 if arm in MCOL else NEWT(arm)
        for fr,(V,mt,ctr) in zip(FR,mounted(b,m,P,arm,CN,FR)):look(b,V,mt,ctr-np.array([0,.05,0]),c,soft,res,fr)
        return m,arm,res,{t:describe(b,c,t,None) for t in {r[4] for r in res}}
    except Exception as e:return m,arm,repr(e)[:200],{}
if __name__=='__main__':
    J=[(m,a) for m in Bz for a in ARMS if not(a in('CD_280','CD_296','CD_294') and SEX.get(m)=='男')]
    with Pool(4) as p:R=p.map(f,J,2)
    json.dump(R,open(OUT,'w'));E=[r for r in R if isinstance(r[2],str)];print(len(R),'cases',len(E),'errors',E[:3])
