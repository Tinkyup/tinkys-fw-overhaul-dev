"""Is the seat of the trousers closed? The rider alone, without mount and capes, seen from behind and from below in the saddle: bare skin of the hips (red) must not show in the middle of the
seat, nor a place where one looks into the outfit and through it (pink: only the inside of cloth on the far side). The lining of a tunic that lies over the trousers is blue. Found in the running pictures of CD_004 and CD_x04 (2026-12-26). python3 seat.py MODELS_DIR OUT.jpg CD_...  -> pixels per outfit, and a sheet of the worst"""
import sys,os,pickle
import numpy as np
from contact import Body_,posed,CACHE
from tview import ras,normals,rot,label,rider
from rideredit import Edit
from autocut import kind
from multiprocessing import Pool
from PIL import Image
def one(x):
    c={};f0=Edit.pieces if not hasattr(Edit,'_p') else Edit._p;Edit._p=f0;Edit.pieces=lambda e,n:c.setdefault(n,f0(e,n)) if n not in c else c[n]   # the same answer every time
    d,m=x;path=None if d=='-' else f'{d}/{m}.zst';b=rider(m,path);e=Edit(m,path) if path else Edit(m);n0=np.concatenate([[n]*k for n,k in b.parts]);F=b.F;keep=np.ones(len(F),bool);o=0
    body=np.array(['Body' in n for n in n0]);off=0;vo=0
    for n,q in e.sh.items():
        if 'hadow' in n:continue
        L=len(q['P0'])
        if 'Body' not in n:
            pc=e.pieces(n);small=np.bincount(pc)<60;keep[np.isin(F[:,0],np.flatnonzero(small[pc])+vo)]=False
            for i in np.flatnonzero(~small):
                v=np.flatnonzero(pc==i)
                try:k=kind(e,n,i)[0]
                except Exception:continue
                if k=='cape' or k in('arm','thing') and q['P0'][v,1].min()>.62 and e.on(n,'Leg|Hip')[v].mean()<.3:keep[np.isin(F[:,0],v+vo)]=False
        vo+=L
    keep&=b.tid!=-2;y=b.V[F][:,:,1].mean(1);best=(-1,None,'')
    for arm in os.environ.get('ARMS','CD_282,CD_290').split(','):
        f=f'{CACHE}{m}.{arm}.pkl'
        if not os.path.exists(f):continue
        for s in pickle.load(open(f,'rb')):
            if s[1] is None or s[0] not in('RunLoop','IdleLoop') or s[1] and s[0]=='IdleLoop' and best[2].startswith(arm+' Idle'):continue
            V=posed(b,s[2]);G=F[keep];N=np.cross(V[G[:,1]]-V[G[:,0]],V[G[:,2]]-V[G[:,0]]);t=0;im=[]
            for p in(-25,5,30):
                R=rot(180,p).T;Q=np.ascontiguousarray((V-s[3]-np.array([0,-.04,0]))@R);z=(N@R)[:,2];W=240;tid=np.zeros(len(G),int);uv=np.zeros((len(G)*3,2));g=np.arange(len(G)*3).reshape(-1,3);c=np.where(body[keep]&(y[keep]<.96)&(y[keep]>.62),1,np.where(body[keep],3,np.where(z<0,2,0)))
                tex=np.array([[[150,150,150],[255,0,0],[0,60,255],[225,195,170]]],np.uint8);uv[:,0]=np.repeat((c+.5)/4,3);q=Q[G].reshape(-1,3);zb=np.full((W,W),-1e9);I=np.zeros((W,W,3));I[:]=(58,62,70)
                nn=np.repeat((N@R)/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None],3,0);nn=np.where(nn[:,2:]<0,-nn,nn);nn=np.ascontiguousarray(nn);k=z>0;I2=I.copy();zb2=zb.copy();ras(q,g,uv,tid,tex,np.array([200,170,150.]),W,W,430.,.5,zb,I,nn);ras(q,g[k],uv,tid[k],tex,np.array([200,170,150.]),W,W,430.,.5,zb2,I2,nn)
                hole=(np.abs(I2-(58,62,70)).max(2)<2)&(np.abs(I-(58,62,70)).max(2)>=2);red=(I2[...,0]>2.2*I2[...,1]+20);I[hole]=(255,0,255);I[red]=(255,0,0);h=(hole|red)[60:190,75:165];t+=int(h.sum());im.append(I.astype(np.uint8))
            if t>best[0]:best=(t,np.concatenate(im,1),f'{arm} {s[0]} {s[1]}')
    return m,best
if __name__=='__main__':
    with Pool(4) as p:r=[(m,b) for m,b in p.imap(one,[(sys.argv[1],m) for m in sys.argv[3:]]) if b[1] is not None]
    r.sort(key=lambda x:-x[1][0]);print(*(f'{m}:{b[0]}' for m,b in r));a=[label(b[1],f'{m} {b[2]} {b[0]}',16) for m,b in r[:24]];a+=[np.zeros_like(a[0])]*(-len(a)%2);Image.fromarray(np.concatenate([np.concatenate(a[i:i+2],1) for i in range(0,len(a),2)])).save(sys.argv[2],quality=88)
