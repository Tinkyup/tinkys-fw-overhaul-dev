"""CD_042y: long black trousers with the gold zigzag of his skirt rising from the ankle, over his gold anklets; the green skirt and his apron end over the thighs with their gold hems"""
from atelier import *
def build(g):
    a=A(g);a.lie=dict(H=.5,also=[22]);D=g.shape;o=[91,92,93];a.ready({D:[2,5,17,23]+o});a.drop([5,17,94,106,97,98,100,101,102,103,165,75]+o);a.coat(2,.80,slim=.42);a.coat(23,.80,slim=.8)
    bl=g.fabric(530,1700,640,1780,size=70);gold=g.fabric(490,1200,920,1245,size=40);gr=g.fabric(200,120,500,420,size=120)
    p=a.pants('regular',bl,hem=.32,decos=[a.teeth(8,.74,.57,.20,gr),a.zig(8,.74,.57,2.8,gold),a.ring(.345,4,gold),a.seam(270)])
