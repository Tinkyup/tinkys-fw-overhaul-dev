"""CD_x07: the gown of feathers as a short riding skirt, whole: each feather with its golden quill, its ring and the pink tip as on the long one, over a second row in pale jade; open before her own shorts; the golden
shells, leaves and chains lie over it, the two dark tails behind short and whole under the ruffle; without the pendants whose strings end higher now"""
from atelier import *
def build(g):
    a=A(g);a.drop([34,35,108,109,121,122,75,76,83,84,62,66,57,58]);D=g.shape;q=g.e.sh[D];pc=a.pc();O=edit(g.m).sh[D]['P0'];X=q['P'];g.e.cover(D,np.flatnonzero(pc==0));a.drop([5,11,12,17,18]+[i for i in range(37,pc.max()+1) if (pc==i).any() and O[pc==i,1].min()<.735 and O[pc==i,1].max()<.85 and np.hypot(O[pc==i,0],O[pc==i,2]).mean()>.18])   # of the leaf fringe the upper row stays: the lower one hid the feathers
    v=np.flatnonzero(np.isin(pc,[23,24]));o=O[v];X[v,1]=1.0-(1.0-o[:,1])*.33;X[v,0]=o[:,0]*.80;X[v,2]=-.105+(o[:,2]+.09)*.16;q['done'][v]=True
    teal=g.fabric(470,1880,540,1900,size=14).dyed((58,166,156));jade=teal.dyed((150,232,212));gold=g.fabric(1820,2200,1880,2300,size=30).dyed((226,170,96));pink=teal.dyed((246,214,240));fe=g.cut(466,1626,544,2040);H=.735;W=18.
    side=lambda x:H+.045*np.exp(-((np.asarray(x)-20)/26.)**2)+.125*np.exp(-((180-np.asarray(x))/48.)**2)
    tip=lambda x,p=0.:.030*np.abs(np.sin(np.radians((np.asarray(x,float)-p)*180/W)))**.75
    def row(p,f,full):
        def d(c):
            for i in range(-1,int(180/W)+2):
                x=p+W*(i+.5);y=float(side(min(abs(x),180.)));c.stamp(fe,[(x-W/2,1.02),(x+W/2,1.02),(x+W/2,y-.032),(x-W/2,y-.032)],mu=f.mu,up=.5) if full else (lambda l:(c.put(l,gold,up=.5)))(c.line([(x,1.0),(x,y+.01)],2.2))
                for s_ in(-1,1):l=c.line([(x+s_*W/2,1.02),(x+s_*W/2,y-.002)],1.8);c.ink(l,1.,(14,74,76));c.groove(l,1.1,(14,74,76))
            x=np.arange(12,190,.4);e=c.line(np.c_[x,side(np.minimum(x,180))-tip(x,p)+.0025],4.);c.put(e,gold,up=.8);c.ink(e,.8,(126,84,40))
        return d
    a.drop([145,146])   # two lone golden tips of the lower fringe
    for n,b in g.e.sh.items():
        if 'Body' in n and 'hadow' not in n:P=b['P0'];Y=b['P'];w=np.flatnonzero((P[:,1]>.90)&(P[:,1]<1.075)&(np.abs(P[:,0])<.22)&(g.e.on(n,'Arm|Hand|Finger|Wrist|Elbow')<.1));t=1-.014*np.clip((1.075-P[w,1])/.03,0,1)/np.maximum(np.hypot(Y[w,0],Y[w,2]),.05);Y[w,0]*=t;Y[w,2]*=t;b['done'][w]=True   # the hip came through the cloth under the ruffle
    a.asis([2,19]);a.above([10],over=[19],gap=.004,low=.85,top=1.15)
    g.loose=[("_Dress__Mat_Dress",36)];a.skirt(jade,lambda x:side(x)-.012-tip(x,W/2+18),top=1.0,name='under',span=(18.,180.),on=[],over=[],flare=.17,lift=.003,level=True,pleats=20,depth=.004,decos=[row(18+W/2,jade,False)])
    a.skirt(teal,lambda x:side(x)-tip(x,18),top=1.0,name='feathers',span=(18.,180.),on=[],over=[2,3,6,9,10,13,14,15,16,19],flare=.19,lift=.011,level=True,pleats=20,depth=.005,decos=[row(18.,teal,True)])
