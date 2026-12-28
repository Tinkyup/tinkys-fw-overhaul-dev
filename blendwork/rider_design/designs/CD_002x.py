"""CD_002x: her blue skirt short, with its border of light arches and knots, open in front over the midnight panel that fades to blue and ends in its gold ornament; the net of gold, the tassels and the bow lie on it; midnight riding shorts with a gold edge, her own stockings and greaves"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    bl=g.fabric(220,900,700,1240,size=120);mid=g.fabric(870,1450,1000,1560,size=70);go=g.fabric(1000,520,1200,600,size=50);ar=g.cut(150,1286,800,1444,key=(60,125,197),tol=26,soft=20);H=.735
    a.drop([6]);a.legfrom=.80;a.shorts(mid,decos=[a.ring(.786,4,go),a.seam(90),a.seam(270)])
    op=lambda x:.10*np.clip((34-x)/24,0,1)**1.3
    hem=lambda x:H+op(x)+.125*np.exp(-((180-x)/48)**2)
    a.skirt(bl,hem,top=1.00,span=(12.,180.),flare=.17,lift=.010,on=[],over=[27,28,29,30]+list(range(43,63)),pleats=20,depth=.004,decos=[a.pleats(20,.95,H+.06,(34,78,140)),a.frieze(ar,H+.075,H-.002,r=.21)])
    q=g.e.sh[D];P=q['P0'];X=q['P'];v=np.flatnonzero((a.pc()==1)&(P[:,1]<1.02));f=P[v,2]>0
    g.e.cover(D,v[f&(P[v,1]<.955)&(np.abs(P[v,0])<.12)]);X[v,1]=np.where(f,np.interp(P[v,1],[.28,.39,.80,1.02],[.765,.845,.875,1.02]),np.interp(P[v,1],[.28,.79,.80,1.02],[.90,.905,.91,1.02]));q['done'][v]=True;g.e.cover(D,v[(~f)&(P[v,1]<.79)]);w=v[X[v,1]<.97];a.drape(D,w)
    a.drop([27,28,29,30]);a.drape(D,np.flatnonzero((a.pc()>=43)&(a.pc()<63)))   # the loose cord ends behind stood out as spikes; the fringes at the hips keep their shape
    a.drop([45,47,49,51,54,56,58,60]);g.e.cover(D,np.flatnonzero((a.pc()==0)&(P[:,1]>.82)&(P[:,1]<.955)))   # the front half of the fringes sank into the raised skirt
    pn=g.cut(30,1525,292,1965,key=(188,188,188),tol=22,soft=10);kn=a.pick(1300,330,1590,620) if 0 else g.cut(1360,360,1580,625,key=(188,188,188),tol=22,soft=10);lo=.795   # her midnight panel before, short and whole: the blue chevron, the fade to blue, the golden knot at its end
    a.tab(mid,pn,0,lo,w=11.,top=.985,point=0.,lift=.020,flare=.16,name='panel',on=[],decos=[a.emblem(kn,0,lo+.030,.060,r=.17,up=1.)])
