"""CD_025y: her own blue gown with both tiers and the white tabard, only shorter, joined at the belt as on foot, her own dark stockings below; riding shorts in the cream of the cape"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cream=g.fabric(200,1330,420,1420,size=70);gold=g.fabric(1330,1100,1380,1220,size=40);loops=g.cut(100,1545,650,1975,key=(226,214,208),tol=30,soft=24);scr=g.cut(1057,1548,1222,1741,key=(228,216,208),tol=30,soft=24);cor=g.fabric(1500,1120,1560,1400,size=40)
    a.legfrom=.652;a.shorts(g.fabric(880,300,1500,480,size=120).dyed(k=.72),decos=[a.ring(.786,5,gold),a.ring(.800,2,gold),a.seam(90),a.seam(270)])
    a.drop([90,91,74,75])   # the coral ribbons beside the tabard ran in and out of the short skirt; the sash above keeps the colour
    P=g.e.sh[D]['P0'];pc=a.pc();bl=g.fabric(880,300,1500,480,size=120)
    a.mine(bl,([4],dict(y0=.98,relief=.7,sew=.04)),([0],dict(y0=1.0,relief=.7,out=.010,sew=.04)),H=.62,front=.06,back=.21,flare=.22);a.follow([11,42,13],0,size='ride')
    q=g.e.sh[D];uv=q['uv']*2048
    for i in range(pc.max()+1):   # the coral ribbons at the wrists: half as long, they reached the horse
        v=np.flatnonzero(pc==i);m=uv[v].mean(0) if len(v) else (0,0)
        if len(v) and 1390<m[0]<1600 and 1060<m[1]<1770 and np.abs(P[v,0]).mean()>.3:h=g.e.X['Jnt_%s_Hand'%('L' if P[v,0].mean()>0 else 'R')];o=P[v][np.linalg.norm(P[v]-h,axis=1).argmin()];q['P'][v]=o+(P[v]-o)*.5;q['done'][v]=True;print('RIBBON',i,len(v))
    a.trim([11],.90)   # its long end stood out behind like a board
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([1],y0=1.0,k=0.33,tilt=0.42,out=0.018,narrow=.1,at=.12),a.lap([13],y0=1.0,k=.55,tilt=.36,out=.026,narrow=.1,at=.12),)]   # front panels whole over the lap
