"""CD_025y: the blue gown short with its pleats, the white tabard before it with the gold scrolls, her own dark stockings below; riding shorts in the cream of the cape"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cream=g.fabric(200,1330,420,1420,size=70);gold=g.fabric(1330,1100,1380,1220,size=40);loops=g.cut(100,1545,650,1975,key=(226,214,208),tol=30,soft=24);scr=g.cut(1057,1548,1222,1741,key=(228,216,208),tol=30,soft=24);cor=g.fabric(1500,1120,1560,1400,size=40)
    a.legfrom=.652;a.shorts(g.fabric(880,300,1500,480,size=120).dyed(k=.72),decos=[a.ring(.786,5,gold),a.ring(.800,2,gold),a.seam(90),a.seam(270)])
    a.drop([90,91,74,75])   # the coral ribbons beside the tabard ran in and out of the short skirt; the sash above keeps the colour
    P=g.e.sh[D]['P0'];pc=a.pc();a.drop([4]);g.e.cover(D,np.flatnonzero(np.isin(pc,(0,1))&((P[:,1]<1.0)|(P[:,1]<1.095)&(np.abs(P[:,0])<.085)&(P[:,2]>0))));H=.735;bl=g.fabric(880,300,1500,480,size=120);dk=(60,84,140);tb=g.cut(1052,1500,1228,2030)
    S=[a.skirt(bl,H,front=.05,back=.125,top=1.05,on=[],over=[11,13,42],flare=.15,lift=.003,pleats=20,depth=.004,decos=[a.pleats(20,1.02,H+.02,dk),a.ring(H+.008,5,gold)])]
    T=a.tab(cream,tb,0,.785,w=20.,top=1.10,point=0.,lift=.021,r=.19,flare=.15,over=[13],decos=[a.ring(.789,5,gold)])
    q=g.e.sh[D];uv=q['uv']*2048
    for i in range(pc.max()+1):   # the coral ribbons at the wrists: half as long, they reached the horse
        v=np.flatnonzero(pc==i);m=uv[v].mean(0) if len(v) else (0,0)
        if len(v) and 1390<m[0]<1600 and 1060<m[1]<1770 and np.abs(P[v,0]).mean()>.3:h=g.e.X['Jnt_%s_Hand'%('L' if P[v,0].mean()>0 else 'R')];o=P[v][np.linalg.norm(P[v]-h,axis=1).argmin()];q['P'][v]=o+(P[v]-o)*.5;q['done'][v]=True;print('RIBBON',i,len(v))
    a.trim([11],.90)   # its long end stood out behind like a board
    a.asis([3,11,13,*range(47,52)],out=.008,parts=S,gap=.004);a.under_plate(T,[13],gap=.004)   # sash, ribbon and garland in the game's own shape
