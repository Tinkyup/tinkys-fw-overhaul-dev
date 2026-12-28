"""CD_038y: his own armour and legs; the yellow lattice panels before and behind end above pommel and cantle, their loop moved up; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.recut(D,[14],.79,b=.025,name='panel front');a.recut(D,[13],.865,b=.025,name='panel back')
