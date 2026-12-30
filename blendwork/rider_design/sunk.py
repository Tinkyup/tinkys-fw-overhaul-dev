"""Cloth that visibly goes into the mount: seen from around the rider (12 views), the part of skirts, panels, capes and ornaments that lies up to 7 cm under the mount's surface and joins on to what can be seen of it.
Every mounted class with its own clips and cloth joints (contact.simulate), at rest, riding and attacking, the horse classes with the lance too. Legs, skin and hands are left out: they sit and hold.
python3 sunk.py OUT.pkl DIR|- CD_... ('-': the game's own models): cm2 in the worst view, per class; then where on the outfit (bind pose: height, direction)"""
import sys,os,pickle
import numpy as np
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rider_outfits')]
from contact import *
from scipy import ndimage as nd
SC=200.;H,Wd=300,300;UNDER=.07
VIEWS=[(a,p) for a in(35,-35,75,-75,120,-120) for p in(8,)]+[(a,38) for a in(30,-30,90,-90,150,-150)]+[(180,10)]
@njit(cache=True)
def draw(Q,F,z,ib,sc):
    H,Wd=z.shape
    for t in range(len(F)):
        i,j,k=F[t,0],F[t,1],F[t,2];x0=Wd/2+Q[i,0]*sc;x1=Wd/2+Q[j,0]*sc;x2=Wd/2+Q[k,0]*sc;y0=H/2-Q[i,1]*sc;y1=H/2-Q[j,1]*sc;y2=H/2-Q[k,1]*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                q=a*Q[i,2]+b*Q[j,2]+c*Q[k,2]
                if q>z[y,x]:z[y,x]=q;ib[y,x]=t
def one_(x):
    d,m,a=x
    try:
        b=Body_(m,None if d=='-' else f'{d}/{m}.zst');k=faces(b);so=loose(b);B=b.V[b.F].mean(1);an=np.degrees(np.arctan2(B[:,0],B[:,2]));R=[];FF=b.F.astype(np.int64)[k];so=so[k];B=B[k];an=an[k]
        for s in simulate(b,m,a):
            if s[1] is None:continue
            V=posed(b,s[2]).astype(float);g=np.load(s[4]);G=g['V'].astype(float);GF=g['F'].astype(np.int64);c=s[3]+[0,-.05,0];best=None;fr=None
            for az,p in VIEWS:
                M=rot(az,p).T;zo=np.full((H,Wd),-9.);io=np.full((H,Wd),-1);draw(np.ascontiguousarray((V-c)@M),FF,zo,io,SC);zm=np.full((H,Wd),-9.);im=np.full((H,Wd),-1);draw(np.ascontiguousarray((G-c)@M),GF,zm,im,SC)
                cl=(io>=0)&~so[io];e=zm-zo;hid=cl&(e>0)&(e<UNDER);vis=cl&(e<=0);l,n=nd.label(hid,np.ones((3,3)))
                if not n:continue
                near=nd.binary_dilation(vis&(zm>-8)&(e>-.012),np.ones((3,3)))&hid&(e<.012)   # the line where both surfaces meet
                ok=np.bincount(l[near],minlength=n+1);ok[0]=0;h=(ok>2)[l];ar=h.sum()/SC**2*1e4
                if ar:
                    w=h&(np.abs(an[io])<75)&(io>=0);af=w.sum()/SC**2*1e4
                    if af and (fr is None or af>fr[0]):f=io[w];fr=(af,az,p,s[0],s[1],float(e[w].max()),np.percentile(B[f,1],[10,50,90]).round(2),np.histogram(np.abs(an[f]),[0,30,60,120,181])[0])
                if best is None or ar>best[0]:f=io[h];best=(ar,az,p,s[0],s[1],float(e[h].max()) if ar else 0.,np.percentile(B[f,1],[10,50,90]).round(2) if ar else 0,np.histogram(np.abs(an[f]),[0,30,60,120,181])[0] if ar else 0)
            if best:R.append((best,fr))
        return m,a,R
    except Exception:
        import traceback;return m,a,traceback.format_exc()[-400:]
def say(R,n=3,ref=None):
    """front (within 75 degrees) and all, the worst classes; ref: the same table of the game's own mounted outfits, only what is more than there counts"""
    for m,A in R.items():
        for q,nm in((1,'front'),(0,'all')):
            o=[]
            for a,r in A.items():
                if isinstance(r,str):print(m,a,'ERR',r[-120:]);continue
                r=[x[q] for x in r if x[q]]
                if r:w=max(r,key=lambda x:x[0]);o.append((w[0]-(max((max([x[q][0] for x in B[a] if x[q]],default=0) for B in ref.values() if a in B and not isinstance(B[a],str)),default=0) if ref else 0),a,w))
            o.sort(key=lambda x:-x[0]);print('##' if q else '  ',m,nm,'mean %.0f'%(sum(max(x[0],0) for x in o)/max(len(A),1)),*[f'| {a[3:]} {d:.0f}({w[0]:.0f}) {w[3][0]}{w[4]} az{w[1]},{w[2]} deep{w[5]*100:.0f} y{list(map(float,w[6])) if w[0] else 0} {list(map(int,w[7])) if w[0] else 0}' for d,a,w in o[:n] if w[0]],flush=True)
if __name__=='__main__':
    out,d,*L=sys.argv[1:];R={};REF=pickle.load(open(os.environ['REF'],'rb')) if os.environ.get('REF') else None;os.makedirs(CACHE,exist_ok=True)
    with Pool(int(os.environ.get('N','4'))) as p:
        for m in L:
            for m_,a,r in p.imap_unordered(one_,[(d,m,a) for a in armours(m)+LANCE],1):R.setdefault(m,{})[a]=r
            say({m:R[m]},ref=REF);pickle.dump(R,open(out,'wb'))
