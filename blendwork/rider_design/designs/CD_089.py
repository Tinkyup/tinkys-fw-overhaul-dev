"""CD_089: its own trousers; the cape ends above the saddle (capelist.py), the long ends of the red sash under its knot are left out: they lay over the pommel and stood in the air"""
from atelier import *
def build(g):
    a=A(g);a.drop([15,18,19,80,81,82,83,86,87,111,112,113,114,115])
    a.charm([i for i in [*range(134,136),137,138,139,*range(141,153),*range(205,215)]])   # the gold coins of the hip cloth keep their shape
