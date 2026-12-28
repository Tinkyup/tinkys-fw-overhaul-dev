"""CD_102: dark trousers and boots with the gold cords and rings of the robe; the robe and its teal panels end over the thighs"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;a.drop([7])   # the ornament of the front hem folded up into a bag on the lap
    dk=g.fabric(560,1300,760,1700,size=130);teal=g.fabric(700,800,760,860,size=60);gold=g.fabric(480,400,760,460,size=60);lea=g.fabric(150,1050,300,1200,size=80)
    def cord(c):
        for s in(1,-1):
            t=np.linspace(0,1,30);l=np.c_[90+s*(22-16*t**2),1.04-.36*t];m=c.line(l,4.5);c.put(m,gold,up=1.2,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,24);r=c.line(np.c_[90+s*6+5.5*np.cos(t),.668+.008*np.sin(t)],3.6,True);c.put(r,gold,up=1.3);c.ink(r,1.,dark(gold))
    p=a.pants('regular',dk,hem=.42,decos=[a.field([(66,1.05),(114,1.05),(102,.74),(90,.70),(78,.74)],teal),cord,a.field([(-125,.565),(305,.565),(305,.51),(-125,.51)],teal,edge=(3.6,gold)),a.seam(270)])
    a.boots(lea,.45,[a.band(.016,.010,.41,.16,teal,(3.,gold))],foot='low' if not a.F else 'Flow',cuff=(teal,.036,[a.ring(.446,3.4,gold),a.ring(.419,3.4,gold)]))
    q=g.e.sh[D];f=g.e.faces(D,0);pc=a.pc();b=np.unique(f[pc[f[:,0]]==0]);v=np.flatnonzero((pc==7)&(q['P'][:,2]<-.02)&(q['P'][:,1]<1.02));pol=lambda p:np.c_[np.arctan2(p[:,0],-p[:,2])*.18,p[:,1]*.7];d,i=cKDTree(pol(q['P'][b])).query(pol(q['P'][v]),k=20);n=i[:,0]
    q['W'][v]=q['W'][b[n]];q['I'][v]=q['I'][b[n]];R=np.hypot(*q['P'][b][:,[0,2]].T)[i].max(1)+.010;r=np.hypot(*q['P'][v][:,[0,2]].T);q['P'][v[:,None],[0,2]]*=np.maximum(R/r,1)[:,None];q['done'][v]=True   # the gold panels lie on the robe and move with it
    a.charm([14,16,17,19,21,22,54,55],group=True,bone={'Jnt_C_Hip':.5,'Jnt_C_Spine1':.5})   # the golden pendant is one stiff thing
    # the open robe and its teal panels before, short and whole: dark, over it the teal with the gold edge and corded rings, the grey under-robe between
    P0=q['P0'];v=np.flatnonzero((pc==0)&(P0[:,1]<1.0)&(np.abs(P0[:,0])<.35)&(g.e.on(D,'Arm|Hand|Finger|Wrist|Elbow')<.1));g.e.cover(D,v);H=.76
    gry=g.fabric(1860,300,1960,700,size=80);hb=lambda x:H+.13*np.exp(-((180-np.asarray(x))/48.)**2)
    a.skirt(gry,H+.05,top=1.10,name='robe grey',span=(0.,26.),flare=.10,lift=.003,on=[],level=True)
    a.skirt(dk,hb,top=1.09,name='robe',span=(52.,180.),flare=.15,lift=.004,on=[],over=[3],level=True,pleats=14,depth=.0025,decos=[a.pleats(14,1.05,H+.03,(16,18,22))])
    ht=lambda x:H+.028+.05*np.clip((np.asarray(x)-46)/16,0,1)**2
    def panel(c):
        x=np.arange(12,66,1.);l=np.r_[[(14.5,1.2)],np.c_[x[x>=14.5],ht(x[x>=14.5])+.008],[(62,1.2)]];m=c.line(l,4.2);c.put(m,gold,up=1.1,ao=.4,aomm=3);c.ink(m,1.,dark(gold))
        for x0,y0 in((24,.985),(28,.885)):
            t=np.linspace(0,1,20);m=c.line(np.c_[x0+16*t**2,y0-.085*t],3.4);c.put(m,gold,up=1.1,ao=.4,aomm=3);c.ink(m,1.,dark(gold));t=np.linspace(0,2*np.pi,20);m=c.line(np.c_[x0+2.6*np.cos(t),y0+.010+.0085*np.sin(t)],3.2,True);c.put(m,gold,up=1.2);c.ink(m,1.,dark(gold))
    a.skirt(teal,ht,top=1.09,name='robe panel',span=(11.,62.),flare=.15,lift=.015,on=[],level=True,decos=[panel])
    uv=q['uv']%1*2048;g.e.cover(D,np.flatnonzero((pc==0)&(uv[:,0]>1770)&(uv[:,1]<1020)&(P0[:,1]<1.10)))   # the grey under-robe is the new one up to the belt
    def close():   # the tail of the robe lies close behind: the back of a wyvern's saddle came through its lower end
        v=np.flatnonzero((a.pc()==3)&(q['P'][:,1]<1.03)&(q['P'][:,2]<-.05));t=.022*np.clip((1.03-q['P'][v,1])/.09,0,1);q['P'][v,2]+=t;q['done'][v]=True
    g.late.append(close)
    def over():   # the teal panel behind lies on the dark robe, with its own straight edge: the robe's cut edge lay over it in shreds
        X=q['P']
        for ids,o in(((3,),.012),((8,),.016),((13,15,18,20,23,39),.016)):
            v=np.flatnonzero(np.isin(a.pc(),ids)&(P0[:,2]<-.02));k=o*np.clip((1.36-P0[v,1])/.08,0,1);r=np.maximum(np.hypot(X[v,0],X[v,2]),.04);X[v,0]*=1+k/r;X[v,2]*=1+k/r;q['done'][v]=True
    g.late.append(over)
