"""CD_052: pleated grey-beige trousers gathered at the ankle under a teal cord, with the teal scroll of his robe on the thigh; the robe ends over the thighs with its lined hem"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;k=[21,26,32,50];a.ready({D:[2,4]+k});a.drop([4]+k);a.coat(2,.80,slim=.42,cut=False)
    be=g.fabric(1620,1150,1650,1330,size=60);te=g.fabric(1490,1415,1840,1450,size=30);scr=a.vivid(596,1121,1034,1318);pale=g.fabric(700,1400,950,1700,size=120)
    p=a.pants('straight',be,hem=.278,decos=[a.pleats(14,1.02,.27,(96,92,84)),a.field([(48,1.05),(132,1.05),(122,.63),(90,.57),(58,.63)],pale,edge=(3.5,be.dyed(k=.86))),a.emblem(a.turn(scr),90,.672,.105,r=.095),a.ring(.298,8,te)])
    g.inside(p,D,[2],gap=.007,wide=2,deep=.06)
    g.inside(p,a.tube('sock',g.fabric(1870,1660,1960,1740,size=50),.28,.17,[a.pleats(20,.27,.18,(120,76,60))],out=.009),gap=.003,wide=2)
