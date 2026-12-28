"""CD_050: her blue gown as a short riding skirt, whole: the scalloped hem with the dark arrows and gold drops, the coral band with its zigzag above it, open before the white pleated underskirt; corset, coral belt
and golden cage as they were; blue riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];P=q['P0'];pc=a.pc();uv=q['uv']%1
    bl=g.fabric(1000,1660,1200,1900,size=110);cor=g.fabric(1810,1100,1970,1160,size=40).dyed((226,164,146),mu=(0,190,255,255));braid=g.cut(355,240,1135,335);gold=g.fabric(1810,1100,1970,1160,size=40);wh=g.fabric(1590,720,1690,850,size=60).dyed((238,234,236));H=.735
    ar=g.cut(124,26,236,206,key=(82,138,224),tol=60,soft=20);ink=(38,82,160)
    a.shorts(bl,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    g.e.cover(D,np.flatnonzero((pc==1)&~((uv[:,0]>.49)&(uv[:,0]<.80)&(uv[:,1]>.49)&(uv[:,1]<.80)&(P[:,1]>.86))));a.drop([3,14,21,57,58]);a.drop([i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i,1].max()<.80 and P[pc==i,1].min()>.32 and i not in(4,5,19)])
    v=np.flatnonzero(pc==19);q['P'][v,1]=np.interp(P[v,1],[.70,.96],[.87,.975]);q['P'][v,2]=P[v,2]*.86;q['done'][v]=True   # the golden point behind ends above the saddle
    g.loose=[('_Dress__Mat_Dress',4),('_Dress__Mat_Dress',5),('_Dress__Mat_Dress',19)]   # the golden cage is metal: it keeps its shape and its own joints
    lobe=lambda x:.013*np.sqrt(np.abs(np.sin(np.radians((np.asarray(x,float)-4)*180/16.))))
    side=lambda x:H+.05*np.exp(-(np.asarray(x)/32.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)
    a.skirt(wh,lambda x:side(x)+.004,top=1.015,name='white',span=(0.,44.),on=[],over=[1],flare=.16,lift=.003,level=True,pleats=36,depth=.004,decos=[a.pleats(36,1.0,H+.02,(196,190,204)),a.ring(H+.075,2.4,gold)])
    def hem(c):
        x=np.arange(-6,186,.5);y=side(np.abs(x))
        m=c.poly(np.r_[np.c_[x,y+.098],np.c_[x,y+.074][::-1]]);c.put(m,cor,up=.6);c.ink(m,1.1,(120,66,60))
        z=np.arange(-8,190,4.);zy=side(np.abs(z))+.086+np.where(np.arange(len(z))%2,.008,-.008);l=c.line(np.c_[z,zy],3.6);c.put(l,bl.dyed(k=1.02),up=.5);c.ink(l,.8,(30,70,130))
        for i in range(-1,12):
            t=4+16*i;yy=float(side(abs(t)));a.emblem(ar,t,yy+.030,.058,r=.205,up=1.1)(c)
        c.ink(c.line(np.c_[x,y-lobe(np.abs(x))+.0015],2.),1.,ink)
    a.skirt(bl,lambda x:side(x)-lobe(x),top=1.02,name='gown',span=(24.,180.),on=[],over=[1,4,5,19],flare=.17,lift=.010,level=True,pleats=30,depth=.004,decos=[a.pleats(15,1.0,H+.13,ink),hem])
