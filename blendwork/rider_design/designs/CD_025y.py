"""CD_025y: her own blue gown with both tiers and the white tabard, made anew for the saddle (owner, 2026-12-30: "why is there a bump", "still bulging": the long gown gathered up stood off the hips), the two tiers falling free from under the belt as on foot, her own dark stockings below; riding shorts in the cream of the cape"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cream=g.fabric(200,1330,420,1420,size=70);gold=g.fabric(1330,1100,1380,1220,size=40);loops=g.cut(100,1545,650,1975,key=(226,214,208),tol=30,soft=24);scr=g.cut(1057,1548,1222,1741,key=(228,216,208),tol=30,soft=24);cor=g.fabric(1500,1120,1560,1400,size=40)
    a.legfrom=.652;a.shorts(g.fabric(880,300,1500,480,size=120).dyed(k=.72),decos=[a.ring(.786,5,gold),a.ring(.800,2,gold),a.seam(90),a.seam(270)])
    a.drop([90,91,74,75])   # the coral ribbons beside the tabard ran in and out of the short skirt; the sash above keeps the colour
    P=g.e.sh[D]['P0'];pc=a.pc();bl=g.fabric(880,300,1500,480,size=120)
    g.nohold=[(D,11),(D,42),(D,13)]   # the sashes lie on the skirt, they do not hold it
    q=g.e.sh[D];v=np.flatnonzero((pc==4)|(pc==0)&(P[:,1]<1.075));q['drop'][v]=9;q['done'][v]=True
    ink=dark(bl,.55);sh=(.62,.66,.80)
    # both tiers of the gown as cloth of their own, each with its folds and a free hem (owner, 2026-12-30: "still rolled up or not flowing naturally")
    lo=lambda x:.790+.045*np.exp(-(np.asarray(x,float)/30)**2)+.060*np.clip((np.asarray(x,float)-88)/52,0,1);up=lambda x:lo(x)+.075
    def edge(h,top,k):
        def draw(c):
            a.foldshade(h,top=top,k=k,col=sh)(c);t=np.linspace(-9,190,60)
            c.groove(c.line(np.c_[t,np.full(60,h+.010)],1.8),.5,ink)
        return draw
    a.gown(bl,top=1.08,hem=lo,folds=(0,16,33,50,68,86,104,122,141,160,180),amp=.009,out=.95,lip=.006,span=(19.,180.),decos=[edge(.790,1.06,.55)],name='skirt0')
    a.gown(bl,top=1.10,hem=up,folds=(0,25,43,60,78,96,114,132,151,170),amp=.008,out=.985,lip=.008,lift=.005,span=(20.,180.),decos=[edge(.875,1.08,.5)],name='skirt')
    # the white tabard, cut short: her own scrollwork whole on it, the gold hem and edges
    v=np.flatnonzero((pc==1)&(P[:,1]<1.075));q['drop'][v]=9;q['done'][v]=True;pan=g.cut(1056,1492,1230,2030);wh=g.fabric(1085,1200,1160,1330,size=40) if 0 else g.fabric(380,1150,520,1290,size=70)
    def tab(c):
        a.foldshade(.80,top=1.06,k=0)(c);c.stamp(pan,[(-20.5,1.04),(20.5,1.04),(20.5,.812),(-20.5,.812)],relief=.4)
        for x_ in(-21.8,21.8):m=c.line([(x_,1.2),(x_,.78)],7);c.put(m,gold,up=.8);c.ink(m,.9,dark(gold))
        m=c.line([(-26,.806),(26,.806)],9);c.put(m,gold,up=.8);c.ink(m,.9,dark(gold))
    a.gown(wh,top=1.10,hem=lambda x:.80+0*np.asarray(x,float),folds=(),out=1.05,lift=.014,span=(0.,23.),swing=1.1,droop=.45,decos=[tab],name='skirt3')
    q=g.e.sh[D];uv=q['uv']*2048
    for i in range(pc.max()+1):   # the coral ribbons at the wrists: half as long, they reached the horse
        v=np.flatnonzero(pc==i);m=uv[v].mean(0) if len(v) else (0,0)
        if len(v) and 1390<m[0]<1600 and 1060<m[1]<1770 and np.abs(P[v,0]).mean()>.3:h=g.e.X['Jnt_%s_Hand'%('L' if P[v,0].mean()>0 else 'R')];o=P[v][np.linalg.norm(P[v]-h,axis=1).argmin()];q['P'][v]=o+(P[v]-o)*.5;q['done'][v]=True;print('RIBBON',i,len(v))
    a.drop([42]);v=np.flatnonzero((pc==13)&(P[:,1]<1.04));q['P'][v,1]=1.04+(P[v,1]-1.04)*.72;q['done'][v]=True   # the gold loop a little shorter than the tabard, off the saddle
    a.trim([11],.925)   # its long end stood out behind like a board
