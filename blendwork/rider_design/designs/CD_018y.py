"""CD_018y: dark red breeches with the gold double hem of his tunic, the emblem of his shield cloth on a rounded panel over each hip, his white and red strips, plates and greaves over them"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[1,2,20,27]});a.drop([1,2,20,27])
    red=g.fabric(560,740,740,900,size=110).dyed(k=1.25);wine=g.fabric(1550,960,1620,1000,size=40).dyed((86,24,30));gold=g.fabric(910,1380,980,1800,size=60);seal=a.pick(1515,700,2047,1225)
    p=a.pants('baggy',red,hem=.42,decos=[a.stripe(90,20,wine,y1=.60,edge=(3,gold)),a.ring(.595,9,gold),a.ring(.578,3,gold),a.seam(270)],under=[12,13]);g.inside(p,D,[14,15,38,4,19]+list(range(41,61)),gap=.004)
    a.hip('seal','round',90,wine,.080,1.06,.775,w1=.088,lift=.034,lines=[(0,3.4,gold)],stamps=[(seal,.890,.205)])
