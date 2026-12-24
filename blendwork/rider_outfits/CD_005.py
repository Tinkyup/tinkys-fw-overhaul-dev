"""Smyrnos (CD_005), rider version. The black skirt becomes wide trousers with its gold hem just above the ankles; the slit on the right is
sewn up. The blue sash's front end is a short flap on the saddle,
its back end stops at the belt (both ran into the saddle and the armour)."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_005');n='CD_005_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];sash=pc==3
    e.trousers(n,np.flatnonzero(pc==2),([.06,.97],[.20,.97]),([.20,.30,.50,.70,.86],[.125,.140,.142,.125,.118]),split=.93,flat=.33,slit=(-1,[.10,.13,.20,.26,.33,.41,.48],[16.5,17,22,27,32.7,39,45],[57.8,57.8,58,58,57.3,57.3,46],45))
    low=P0[:,1]<.97;loose=(P0[:,1]<.30)&(np.abs(P0[:,0])<.13)
    front=np.flatnonzero(((sash|loose)&low&(P0[:,2]>.1))&(e.on(n,'Ap_|Apron')>.3))
    back=np.flatnonzero((sash|loose)&low&(P0[:,2]<-.05)&(e.on(n,'Sk_|Skirt')>.3))
    e.swing(n,front,(0,.97,.14),(.62,.10,.6),20)
    e.hide(n,back)
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|_[LR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.32)&(e.sh[k]['P0'][:,1]<.9)))
    e.main=n;e.panels={'front':front,'trousers':np.flatnonzero(pc==2)}   # for sash_check.py
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
