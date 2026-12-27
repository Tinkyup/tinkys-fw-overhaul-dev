"""CD_025y: gown and tabard end on the thigh, her own dark stockings below; riding shorts in the cream of the cape"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    cream=g.fabric(200,1330,420,1420,size=70);gold=g.fabric(1330,1100,1380,1220,size=40);loops=g.cut(100,1545,650,1975,key=(226,214,208),tol=30,soft=24);scr=g.cut(1057,1548,1222,1741,key=(228,216,208),tol=30,soft=24);cor=g.fabric(1500,1120,1560,1400,size=40)
    a.legfrom=.652;a.shorts(cream,decos=[a.ring(.786,4,gold),a.seam(90),a.seam(270)])
    a.drop([90,91,74,75])   # the coral ribbons beside the tabard ran in and out of the short skirt; the sash above keeps the colour
