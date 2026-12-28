"""CD_031: the brown skirt short, with its engraved lozenges and double line along the hem and her black tabs with the gold fringe before and behind; brown riding shorts with a gold edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc();a.drop([2,10]);g.e.cover(D,np.flatnonzero((pc==1)&(P[:,1]<.935)))
    br=g.fabric(150,1350,430,1650,size=60).dyed((122,102,72));dk=g.fabric(1090,1400,1200,1900,size=60).dyed((62,50,38));gold=g.fabric(1345,1055,1500,1210,size=60);bk=g.fabric(460,520,700,560,size=30);tab=g.cut(1130,560,1246,1166,key=(188,188,188),tol=22,soft=12)
    a.shorts(dk,top=1.0,decos=[a.field([(-125,1.2),(305,1.2),(305,.90),(-125,.90)],br),a.ring(.786,4,gold),a.seam(90),a.seam(270)]);g.bare(.88,1.015);H=.735;ln=(66,52,36)
    def eng(c):
        for y in(H+.012,H+.022):c.groove(c.line([(-10,y),(195,y)],1.2),.8,ln)
        for x in(45,90,135):
            for k in(1.,.55):c.groove(c.line([(x,H+.038+.075*k),(x+9*k,H+.075),(x,H+.112-.075*k),(x-9*k,H+.075)],1.2,True),.8,ln)
        c.ink(c.poly([(-10,H+.002),(195,H+.002),(195,H-.05),(-10,H-.05)]),1.4,ln)
    a.skirt(br,H,top=1.05,snug=True,on=[('Dress',1)],over=[7],front=.05,back=.125,flare=.10,decos=[eng])
    for n,c0,lo in(('skirt front',0,.80),('skirt back',180,.875)):
        w=12.5;h=lambda x,c0=c0,lo=lo:lo+.030*np.abs(x-c0)/w
        a.skirt(bk,h,top=1.02,on=[('Dress',1)],name=n,span=(0.,w) if c0==0 else (180-w,180.),flare=.10,lift=.013,level=True,decos=[a.emblem(tab,c0,(1.01+lo)/2,1.01-lo,r=.17)])
    q=g.e.sh[D];v=np.flatnonzero((a.pc()==1)&(q['P0'][:,1]<1.08));r=np.hypot(q['P'][v,0],q['P'][v,2]);y_=q['P0'][v,1];t=1+(.006*np.clip((1.08-y_)/.03,0,1)*np.clip((y_-.985)/.02,0,1)-.016*np.clip((.985-y_)/.02,0,1))/np.maximum(r,.03);q['P'][v,0]*=t;q['P'][v,2]*=t;q['done'][v]=True   # skin came through the black bodice at the hips
