"""CD_038y: his own armour and legs; the yellow lattice panels before and behind end above pommel and cantle, their loop moved up; the cape ends above the saddle (capelist.py)"""
from atelier import *
def build(g):
    a=A(g);D=g.shape;a.recut(D,[14],.86,b=.025,name='panel front');a.recut(D,[13],.865,b=.025,name='panel back')
    a.closed(0,lo=.80,hi=1.0,f=g.fabric(480,1300,1250,1500,size=90).dyed((30,30,33)))   # beside the lattice panel the hips were open: his black breeches go up to the belt
