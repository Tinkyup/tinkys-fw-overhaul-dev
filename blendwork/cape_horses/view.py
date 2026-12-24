"""Pictures: cape in red (own faces), rider light grey, mount/armour tan; cape pixels under the mount shown through in bright blue."""
from run import *
from PIL import Image
@njit(cache=True)
def rasz(Q,F,col,H,Wd,sc,zb,img,Nn):
    for t in range(len(F)):
        x0,y0,z0=Q[F[t,0]];x1,y1,z1=Q[F[t,1]];x2,y2,z2=Q[F[t,2]]
        x0=Wd/2+x0*sc;x1=Wd/2+x1*sc;x2=Wd/2+x2*sc;y0=H/2-y0*sc;y1=H/2-y1*sc;y2=H/2-y2*sc
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(np.ceil(min(y0,y1,y2)))),min(H-1,int(max(y0,y1,y2)))+1):
            for x in range(max(0,int(np.ceil(min(x0,x1,x2)))),min(Wd-1,int(max(x0,x1,x2)))+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-6 or b<-1e-6 or c<-1e-6:continue
                z=a*z0+b*z1+c*z2
                if z>zb[y,x]:
                    zb[y,x]=z;sh=.35+.65*abs(Nn[t,0]*.35+Nn[t,1]*.45+Nn[t,2]*.82)
                    for q in range(3):img[y,x,q]=col[q]*sh
def pic(parts,ctr,yaw,pit,H=420,sc=190):
    R=rot(yaw,pit).T;zb=np.full((H,H),-1e9);im=np.zeros((H,H,3));im[:]=(38,42,50)
    for V,F,col in parts:
        Q=(V-ctr)@R;n=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12);rasz(Q,F,np.array(col,float),H,H,sc,zb,im,n)
    return im
def show(bm,horse,arm,aset,cn,path=None,ks=(0,4),views=((180,10),(140,15),(90,5)),**kw):
    r=case(bm,horse,arm,aset,cn,keep=True,**kw);b=r[2];rows=[]
    for k in ks:
        Vc,Fc,Vm,Fm,ctr=r[1][k];rows.append(np.concatenate([pic([(Vc,Fc,(215,40,40)),(Vc,b.F,(215,215,220)),(Vm,Fm,(190,150,90))],ctr,*v) for v in views],1))
    im=np.concatenate(rows).astype(np.uint8)
    if path:Image.fromarray(im).save(path)
    return r[0],im
