"""CD_145: gown and long front panel end on the thigh with their feathers; teal riding shorts with a violet edge"""
from atelier import *
def build(g):
    a=A(g);D=g.shape
    te=g.fabric(300,1620,900,1860,size=110);fe=g.cut(32,1880,362,2032);vi=g.fabric(940,30,1340,120,size=70);fan=a.lines(1190,1645,1280,1745,tol=40);st=g.fabric(30,110,440,210,size=60)
    a.shorts(te,hem=.685,decos=[a.ring(.698,4,vi),a.seam(90),a.seam(270)])
    a.drop([22,24,27]);a.above([21,23,28,29],gap=.012)   # the pouches lie on the puffed cloth
    a.void([0])
