"""CD_x07: the petals of the gown and its tails end on the thigh over her own shorts (capelist.py), the two dark tails behind short and whole under the ruffle; without the pendants whose strings end higher now"""
from atelier import *
def build(g):
    a=A(g);a.drop([34,35,108,109,121,122]);D=g.shape;q=g.e.sh[D];pc=a.pc();O=edit(g.m).sh[D]['P0'];X=q['P']
    g.e.cover(D,np.flatnonzero(np.isin(pc,[0,3])&(O[:,1]<.97)&(X[:,1]>.995)&(X[:,2]<-.04)))   # lining that the short gown had pushed up through the ruffle
    v=np.flatnonzero(np.isin(pc,[23,24]));o=O[v];X[v,1]=1.0-(1.0-o[:,1])*.33;X[v,0]=o[:,0]*.80;X[v,2]=-.105+(o[:,2]+.09)*.16;q['done'][v]=True;a.drape(D,v)
