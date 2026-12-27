"""CD_007: the petal skirt ends on the thigh, her own vines and gold greaves below, with boots of dark leaf leather; riding shorts of the vines' green"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    white=g.fabric(1380,1560,1460,1660,size=60).dyed((222,226,224));vine=g.fabric(20,960,170,1020,size=40).dyed((50,98,96));leaf=g.fabric(1100,220,1180,260,size=30).dyed((30,72,76));pale=g.fabric(1250,560,1330,620,size=40);gold=g.fabric(520,1395,740,1420,size=20)
    a.drop(range(1,8),g.e.named('Keep')[0]);a.drop([i for i in a.find(-1,.70) if a.e.sh[D]['uv'][a.pc()==i].min(0)[0]*2048>1060 and (a.pc()==i).sum()<260]);a.shorts(vine,decos=[a.ring(.786,4,pale),a.seam(90),a.seam(270)])
    b=a.boots(leaf,.45,[a.zig(6,.44,.40,4,pale),a.seam(180,y0=.44,y1=.2,ink=(16,40,44))],foot='Flow',strap=False,cuff=(pale,.030,[a.ring(.447,2.5,vine),a.ring(.427,2.5,vine)]))
