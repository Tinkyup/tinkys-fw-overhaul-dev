"""CD_091y: the gown ends on the thigh with its tassels, braid and ringed border; olive riding shorts"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.drop([i for i in a.find(.10,.32,-1) if a.e.sh[D]['P0'][a.pc()==i][:,2].max()<-.15])
    ol=g.fabric(630,500,800,740,size=100);cr=g.fabric(560,1035,800,1075,size=40);br=g.cut(137,90,222,1010);rg=a.lines(285,1738,705,1936,tol=40)
    a.shorts(ol,decos=[a.ring(.786,4,cr),a.seam(90),a.seam(270)])
