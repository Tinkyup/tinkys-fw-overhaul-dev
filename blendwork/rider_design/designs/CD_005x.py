"""CD_005x: his own black and violet legs with their gold lines stay; the long coat tails and the sash end over the thighs, each with its curved gold hem"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.ready({D:[1,9,10,13]});a.legs([0]);[a.coat(i,.79,slim=.35) for i in(9,10,13)];a.coat(1,.80,slim=.6)
