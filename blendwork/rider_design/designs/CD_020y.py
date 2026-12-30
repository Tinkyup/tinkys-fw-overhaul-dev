"""CD_020y: his own orange skirt with its stars, only shorter; full breeches of his orange cloth with the yellow stars and arches of its hem, gathered into black cuffs with gold rings over his boots; the dark apron with its gold drops lies close to the body"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;K=g.e.named('Keep')[0];a.ready({D:[2,8,11],K:[1]});a.drop([8,11]);a.drop([0,2,4,8,10,12],K)
    org=g.fabric(1180,960,1330,1120,size=110);yel=g.fabric(360,1000,500,1150,size=90).dyed((206,176,92));sand=g.fabric(1080,1298,1180,1312,size=14).dyed((176,132,104));black=g.fabric(640,1500,740,1700,size=80)
    hem=g.cut(1118,1160,1362,1325)
    p=a.pants('baggy',org,hem=.42,decos=[a.frieze(g.cut(1167,1158,1315,1300),.70,.555,n=4,r=.10),a.field([(-120,.545),(300,.545),(300,.40),(-120,.40)],black),a.ring(.553,3,black),a.seam(92,ink=(120,52,30))],under=[5,6])
    v=np.flatnonzero(np.isin(a.pc(),[3,10]));q=g.e.sh[D];q['P0'][v]=edit(g.m).sh[D]['P0'][v];q['drop'][v]=0;a.rigid([3,10],size=.62,lean=6,bone={'Jnt_C_Hip':.6,'Jnt_R_Leg1Twist':.4})   # the end of the sash whole, with its scrolls and its golden cap, but smaller: it was cut off in the middle of the pattern
    a.tube('cuff',black,.485,.405,[a.ring(.478,3.4,yel),a.ring(.412,3.4,yel)]+[a.studs([(x,.445) for x in range(-90,270,60)],13,yel),a.studs([(x,.445) for x in range(-90,270,60)],9,black),a.studs([(x,.445) for x in range(-90,270,60)],5,yel)],out=.013)

    for n in g.e.sh:   # the dagger behind hangs a hand higher, close under the bundle: on a wyvern it sank into the back of the saddle
        if 'hadow' in n or 'Body' in n or 'Acc' in n:continue
        q=g.e.sh[n];P=q['P0'];k=a.pc(n)
        for i in np.unique(k):
            v=np.flatnonzero(k==i);lo,hi=P[v].min(0),P[v].max(0)
            if n==D and i in(14,31):q['P'][v,1]+=.042*np.clip((1.06-P[v,1])/.08,0,1);q['done'][v]=True
            elif hi[2]<-.10 and hi[1]<1.085 and lo[1]>.75 and lo[0]>-.30 and hi[0]<.30:q['P'][v,1]+=.042;q['done'][v]=True;print('DAGGER',n[-18:],i,lo.round(2),hi.round(2))
    a.mine(org,([2],dict(y0=1.08,low=.36,relief=.25,mid=.05)),H=.66,front=.11,back=.27)
    a.drop([1,2,4,6,8,9,10,11,12,*range(19,67)],K)   # the long dark apron with its drops has no room before the saddle; the three red tabs lie on the skirt with their studs
    g.stiff=getattr(g,'stiff',set())|{(K,3),(K,5),(K,7)};a.follow([3,5,7],(D,2),sh=K,size=('lie',.018,.62));a.follow([15,16],(K,3),sh=K,size=.9);a.follow([13,14],(K,5),sh=K,size=.9);a.follow([17,18],(K,7),sh=K,size=.9)
