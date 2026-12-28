"""CD_037: a short cream skirt with the lilac diamonds and dark arches of the long one, its pleated frill below; the navy strips before and behind end on the thigh; her own laced shoes; navy riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;q=g.e.sh[D];pc=a.pc();sk=g.e.on(D,'Cloth.*Sk_|Skirt')
    g.e.cover(D,np.flatnonzero((pc==0)&(np.abs(q['P0'][:,0])<.40)&(g.e.on(D,'Arm|Hand|Finger')<.1)&((q['P0'][:,1]<.80)|(q['P0'][:,1]<.982)&(q['uv'][:,1]>770/2048)&((q['uv'][:,0]>1240/2048)|(q['uv'][:,0]>.49)&(q['uv'][:,1]>.43)))));a.drop([2,9]);a.bits(lambda P:P[:,1].max()<.23 and np.hypot(*P[:,[0,2]].mean(0))>.17)
    cr=g.fabric(1340,1150,1660,1500,size=120);navy=g.fabric(1660,120,1780,560,size=80);gold=g.fabric(60,1010,150,1080,size=40);x0,y0,x1,y1=1725,997,1916,1487;dia=np.ascontiguousarray(np.swapaxes(g.cut(x0,y0,x1,y1,key=(232,208,186),tol=40,soft=24),0,1));H=.720
    a.shorts(navy,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    S=[a.skirt(cr,H,top=1.03,begin=.99,front=.05,back=.125,flare=.22,lift=.001,name='frill',on=[],over=[35],pleats=44,depth=.007,decos=[a.pleats(44,.86,H,(150,126,104))])]
    S+=[a.skirt(cr,H+.034,top=1.035,begin=.99,front=.05,back=.125,flare=.225,lift=.006,name="skirt over",on=[],over=[35],pleats=12,depth=.003,decos=[a.pleats(12,1.0,H+.14,(196,170,148)),a.frieze(dia,H+.124,H+.036,r=.17)])]
    a.asis([0],out=.011,parts=S,gap=.004,step=.002)
    em=g.cut(1910,460,1975,550,key=(36,38,60),tol=40,soft=24);fr=lambda lo:lambda c:[c.groove(c.line([(x,lo+.055),(x,lo-.05)],1.6),1.,(12,12,24)) for x in np.arange(-15,196,2.6)]
    a.tab(navy,None,0,.835,w=24.,top=1.075,point=0.,lift=.004,flare=.20,decos=[fr(.835)]);a.drop([4,47]);a.rigid([5,23,35],size=.41,move=(0,.045,.028),pivot=(0,.925,.125))   # the long pendant with its stones, whole, a size smaller, on the short tab
    a.tab(navy,None,180,.875,w=13.,top=1.03,point=0.,lift=.030,flare=.20,decos=[a.emblem(em,180,.955,.055,r=.17),fr(.875)])
    g.bare(.16,.385);a.shins(.39)
    def under():   # high on the hip the shorts came through the skirt on a galloping horse: there they lie under it anyway
        for p in g.parts:
            if p.name=='trousers':
                for L in {id(l):l for l in p.L}.values():X=L['P'];d=np.abs(np.degrees(np.arctan2(X[:,0],X[:,2])));L['F']=L['F'][((X[L['F'],1]<.90)|(d[L['F']]<50)|(d[L['F']]>150)).any(1)]
    g.late=[*getattr(g,'late',[]),under]
