"""Smyrnos (CD_005), rider version. The black skirt becomes wide trousers with its gold hem just above the ankles; the slit on the right is
sewn up. The blue sash ends at the belt, front and back (owner, 2026-12-24; its ends ran into the saddle and the armour)."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_005');n='CD_005_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];sash=pc==3
    e.trousers(n,np.flatnonzero(pc==2),([.06,.97],[.20,.97]),([.20,.30,.50,.70,.86],[.125,.140,.142,.125,.118]),split=.93,flat=.33,slit=(-1,[.10,.13,.20,.26,.33,.41,.48],[16.5,17,22,27,32.7,39,45],[57.8,57.8,58,58,57.3,57.3,46],45))
    # below the belt nothing of the sash is left; its fringes are pieces of their own
    fringe=(P0[:,1]<.30)&(np.abs(P0[:,0])<.13)&(pc!=2)&(e.on(n,'Ap_|Apron|Sk_|Skirt')>.3)
    e.hide(n,np.flatnonzero((sash&(P0[:,1]<np.where(P0[:,2]<0,1.045,1.03)))|fringe))
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|_[LR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.32)&(e.sh[k]['P0'][:,1]<.9)))
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
