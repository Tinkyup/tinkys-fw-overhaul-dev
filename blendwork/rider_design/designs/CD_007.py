"""CD_007: the petal skirt ends on the thigh, her own vines and gold greaves below, with boots of dark leaf leather; white riding shorts with the vine lines of the skirt"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40);gold=g.fabric(520,1395,740,1420,size=20)
    K=g.e.named('Keep')[0];kc=a.pc(K);a.drop([i for i in range(kc.max()+1) if i<8 or (kc==i).any() and g.e.sh[K]['P0'][kc==i,1].max()<.90],K);P=g.e.sh[D]['P0'];pc=a.pc();a.drop([i for i in range(pc.max()+1) if (pc==i).any() and P[pc==i,1].min()>.46 and P[pc==i,1].max()<.93]+[33,34,53,54]);a.clear(.90,keep=(1,2,5,8));uv=g.e.sh[D]['uv']*2048;a.drop([i for i in range(pc.max()+1) if (pc==i).any() and 1040<uv[pc==i,0].min() and uv[pc==i,0].max()<1222 and uv[pc==i,1].max()<475 and P[pc==i,1].max()<.93]);g.e.cover(D,np.flatnonzero((pc==5)&(P[:,2]>.0)));a.drop([i for i in a.find(.05,.20) if abs(P[pc==i][:,0].mean())>.18]);q=g.e.sh[D];v=np.flatnonzero(pc==5);q['P'][v,1]=np.interp(P[v,1],[.66,.96],[.80,.96]);r=np.hypot(q['P'][v,0],q['P'][v,2]);q['P'][v]*=np.c_[1+.016/r,np.ones(len(v)),1+.016/r];q['done'][v]=True   # the long leaves behind end above the saddle
    def vines(c):   # the green lines that run slanting down the white skirt
        for x in range(-150,330,60):
            s=np.linspace(0,1,24);l=np.c_[x+34*s+5*np.sin(s*5),1.02-.245*s];m=c.line(l,4.5);c.put(m,vine,up=.8,ao=.3,aomm=3);c.ink(m,.8,(28,60,60))
    a.shorts(white,least=.007,most=.013,decos=[a.ring(.786,5,vine)])
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
    H=.735;heart=g.cut(1056,2,1226,204,key=(187,187,187),tol=26,soft=8);lf=g.cut(1084,332,1206,466,key=(187,187,187),tol=26,soft=8)
    def slant(c):   # the green tendrils of the long skirt, slanting
        for x in range(-20,200,24):s_=np.linspace(0,1,24);m=c.line(np.c_[x+20*s_+3*np.sin(s_*5),1.10-(1.10-H-.03)*s_],4.);c.put(m,vine,up=.8,ao=.3,aomm=3);c.ink(m,.8,(28,60,60))
    a.skirt(white,H,front=.05,back=.125,top=1.12,on=[],over=[2],flare=.15,lift=.007,pleats=12,depth=.004,decos=[slant,a.ring(H+.032,5,vine),a.ring(H+.005,5,vine),*[a.emblem(lf,x,H+.066,.052,r=.21,up=1.) for x in(0,30,60,90,120,150,180)],*[a.emblem(heart,x,H+.052,.072,r=.21,up=1.6) for x in(15,45,75,105,135,165)]])
    q=g.e.sh[D];pc=a.pc()
    for i in(6,7,9,10):   # the gold lies on the boots
        v=np.flatnonzero(pc==i);Q=q['P'];Y=q['P0'][v,1];s_=np.sign(q['P0'][v,0].mean());cx,cz=s_*np.interp(Y,[.09,.35],[.092,.097]),np.interp(Y,[.09,.35],[-.018,-.032]);x,z=Q[v,0]-cx,Q[v,2]-cz;t=1+.009/np.maximum(np.hypot(x,z),.02);Q[v,0]=cx+x*t;Q[v,2]=cz+z*t;q['done'][v]=True
    pc=a.pc();P=q['P0'];g.e.cover(D,np.flatnonzero(pc==5));a.drop([8,57,103,105,107,110]+[i for i in range(103,115) if (pc==i).any() and P[pc==i,2].mean()<-.12 and P[pc==i,1].max()<1.0])   # the remains of the leaf train behind
    P=q['P0'];a.drop([i for i in range(pc.max()+1) if i not in(1,2) and (pc==i).any() and P[pc==i,2].mean()<-.05 and .70<P[pc==i,1].min() and P[pc==i,1].max()<.98 and np.abs(P[pc==i,0]).max()<.3])
