"""CD_042y: long black trousers with the gold zigzag of his skirt rising from the ankle, over his gold anklets; his own black skirt with the green teeth, the green panels with the gold eye, wrap, tassets and pendants, only shorter, the waist as on foot"""
from atelier import *
def build(g):
    a=A(g);g.late=[];D=g.shape;P=g.e.sh[D]['P0'];pc=a.pc()
    bl=g.fabric(530,1700,640,1780,size=70);gold=g.fabric(490,1200,920,1245,size=40);gr=g.fabric(200,120,500,420,size=120);eye=g.cut(204,1190,434,1532)
    p=a.pants('regular',bl,hem=.32,decos=[a.teeth(8,.74,.57,.20,gr),a.zig(8,.74,.57,2.8,gold),a.ring(.345,4,gold),a.seam(270)])
    a.mine(bl,([5],dict(y0=.99,low=.60,fold=True)),([2],dict(y0=.99,low=.60,fold=True,out=.012)),([22],dict(y0=.99,low=.66,fold=True,wide=.20,out=.020)),H=.66,front=.11,back=.27)
    a.follow([75,91,92,93,94,95,97,98,100,101,102,103,105,106,137,139,165,166,181,194],2,size=1.)
    g.last=[*getattr(g,'last',[]),lambda:(a.lap([23],y0=0.99,k=0.35,tilt=0.42,out=0.034,narrow=.1),a.lap([25,46,47,48],y0=0.99,k=1.00,tilt=0.25,out=0.042,narrow=.1),)]   # front panels whole over the lap
    g.last=[*getattr(g,'last',[]),lambda:a.lap([17],y0=.97,k=.20,tilt=.34,out=.030,narrow=0,back=True)]   # the panel under the golden diamond whole
    g.ironed={}   # one line from the belt over the lap
