"""Dante (CD_031, Part 1 and 2), rider version. The long brown skirt becomes wide riding trousers with its slit sewn up; the black panel in
front is shorter and lies on the saddle, the one behind ends at the seat."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_031');n='CD_031_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];skirt=np.flatnonzero(pc==2)
    assert np.allclose(P0[skirt].min(0),(-.16,.10,-.20),atol=.012) and np.allclose(P0[skirt].max(0),(.19,.98,.15),atol=.012)
    e.trousers(n,skirt,([.10,.95],[.17,.95]),([.17,.30,.50,.70,.86],[.120,.122,.122,.115,.112]),split=.93,flat=([.55,.80],[.33,.74]),seam=True,
        slit=(-1,[.107,.31,.417,.523,.584,.657,.74,.831,.869,.888,.905,.92,.932,.945,.97],[31,35.1,38.1,42.4,45.1,48.8,53.7,59.4,64,68,71.9,75.7,87,89.5,89.5],
            [149.3,140.5,135.3,129,126,123,118.3,110.7,104,101,96.4,91.9,91,91,91.5],90,0))
    panel=(pc==1)&(P0[:,1]<.95)&(e.on(n,'Spine')<.5)
    e.swing(n,np.flatnonzero(panel&(P0[:,2]>0)),(0,.95,.11),(.85,.45,.8),24)
    e.swing(n,np.flatnonzero(panel&(P0[:,2]<0)),(0,.95,-.13),(.85,.28,.25),0)
    # the thigh band, the laces and the legs are under the trousers now
    e.hide(n,np.flatnonzero((pc==10)|(pc==16)|(pc==17)|(np.isin(pc,(3,4))&(P0[:,1]>.32))))
    b=np.flatnonzero(pc==11);q['P'][b]=(P0[b]-(0,0,-.015))*(.9,1,.88)+(0,0,-.015);q['done'][b]=True   # the briefs stay inside the seat
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|_[CLR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.32)&(e.sh[k]['P0'][:,1]<.94)))
    e.shadow(n)
    print('panel',panel.sum(),'faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
