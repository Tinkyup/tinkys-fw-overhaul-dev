from sim import *
from PIL import Image,ImageDraw
@njit(cache=True)
def rast(S,N,C,H,Wd,img,zb,idb,ids):
    for t in range(len(S)):
        x0,y0,z0=S[t,0];x1,y1,z1=S[t,1];x2,y2,z2=S[t,2]
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        if abs(den)<1e-9:continue
        for y in range(max(0,int(min(y0,y1,y2))),min(H-1,int(max(y0,y1,y2))+1)+1):
            for x in range(max(0,int(min(x0,x1,x2))),min(Wd-1,int(max(x0,x1,x2))+1)+1):
                a=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den;b=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den;c=1-a-b
                if a<-1e-4 or b<-1e-4 or c<-1e-4:continue
                z=a*z0+b*z1+c*z2
                if z<zb[y,x]:
                    zb[y,x]=z;idb[y,x]=ids[t]
                    for k in range(3):img[y,x,k]=C[t,k]
def view(tris,cols,ids,yaw,pitch=0.,c=(0,.85,0),scale=300,H=640,Wd=640,bg=(225,222,215)):
    a,p=np.radians(yaw),np.radians(pitch)
    Ry=np.array([[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]);Rx=np.array([[1,0,0],[0,np.cos(p),-np.sin(p)],[0,np.sin(p),np.cos(p)]])
    Q=(tris-np.array(c))@(Rx@Ry).T;n=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True).clip(1e-12)
    front=n[:,2]>0;sh=.45+.55*np.abs(n@np.array([.3,.5,.81]))
    C=np.where(front[:,None],cols[:,0],cols[:,1])*sh[:,None]
    S=np.stack([Wd/2+Q[...,0]*scale,H/2-Q[...,1]*scale,-Q[...,2]],-1)
    img=np.ones((H,Wd,3))*np.array(bg);zb=np.full((H,Wd),1e9);idb=np.full((H,Wd),-1)
    rast(S,n,C,H,Wd,img,zb,idb,ids);return img.clip(0,255).astype('u1'),idb,front
class Scene:
    def __init__(s,key):
        s.b=b=Body(PATH[key]);n,P,uv,f,a=b.sh[1];g=armour.parts(P,f);co=g==g[P[f,2].min(1).argmin()]
        s.F=[(0,b.sh[0][3],3)]+[(1,f[co],0)]
        # wrap: shells whose vertices hang on Skirt/Sk bones
        nm=np.array([b.name[i] for i in b.sl]);sk=np.array([bool(re.search('Skirt|__Sk|Sr_|Sw_|Ap',x)) for x in nm]);ii,w=b.W[1]
        ws=(w*sk[ii]).sum(1);tw=ws[f].mean(1)>.3
        s.F+=[(1,f[~co&tw],1),(1,f[~co&~tw],2)]
        for j in(2,3):s.F.append((j,b.sh[j][3],4))
        s.C={0:((150,75,65),(60,80,130)),1:((30,95,160),(20,60,110)),2:((190,160,60),(150,120,40)),3:((120,85,65),(90,60,45)),4:((190,60,40),(150,40,30))}
        s.coat=np.unique(f[co])
    def tris(s,W):
        T=[];C=[];I=[]
        for j,f,k in s.F:
            q=s.b.skin(W,j);T.append(q[f]);C.append(np.tile(np.array(s.C[k],float),(len(f),1,1)));I.append(np.full(len(f),k))
        return np.concatenate(T),np.concatenate(C),np.concatenate(I)
