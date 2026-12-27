"""CD_033y: aqua breeches with the stepped yellow and coral diamonds of her skirt, tucked into her own navy stockings and their gold and turquoise greaves; the long skirt ends over the thighs under its petals"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[0]});a.drop([0])
    aq=g.fabric(560,640,760,720,size=80);dia=g.cut(535,375,790,628,key=(104,188,184),tol=70,soft=20);yel=g.fabric(1120,1000,1250,1080,size=50);cor=g.fabric(1120,1140,1160,1230,size=36);teal=g.fabric(1310,1320,1490,1345,size=24);navy=g.fabric(1720,1050,1900,1200,size=90)
    p=a.pants('tight',aq,hem=.62,decos=[a.frieze(dia,.728,.658,n=6,r=.080),a.ring(.648,8,teal),a.ring(.641,2.4,yel),a.seam(270,ink=(40,120,120))],most=.012,under=[6,7])
    g.inside(p,D,[69,70],gap=.003,deep=.02)
    a.hip('petal','step',90,aq,.082,1.0,.80,lines=[(0,3,yel)],stamps=[(dia,.905,.11,None)])
