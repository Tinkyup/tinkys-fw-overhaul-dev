"""Bonaventure (CD_042y), rider version. The black under-skirt becomes wide riding trousers gathered above the sandals, the green
over-skirt two coat-tails that end above the knee, the front panel is smaller and lies on the saddle; the black sash behind is gone."""
import sys
from rideredit import *
def build(out,o=None):
    e=Edit('CD_042y');n='CD_042y_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0']
    box=lambda k:(P0[pc==k].min(0),P0[pc==k].max(0))
    def find_(lo,hi):
        r=[k for k in range(40) if np.allclose(box(k)[0],lo,atol=.012) and np.allclose(box(k)[1],hi,atol=.012)];assert len(r)==1,r;return np.flatnonzero(pc==r[0])
    under=find_((-.28,.09,-.26),(.28,1.08,.16));over=find_((-.37,.06,-.37),(.37,1.13,.12));tail=find_((-.11,.08,-.40),(.10,.94,-.18))
    e.trousers(n,under,([.09,.97],[.19,.97]),([.19,.23,.30,.50,.70,.86],[.066,.080,.118,.108,.105,.112]),split=.93)
    e.trousers(n,over,([.06,.97],[.43,.97]),([.43,.60,.80,.90],[.150,.142,.132,.118]),span=(60,300),shin=False,hang=.24,out=.03)
    ap=np.flatnonzero(e.on(n,'Ap_|Apron0|Bd_')>.4);ap=ap[P0[ap,1]<1.0];ap=np.setdiff1d(ap,np.flatnonzero(P0[:,1]>1.04))
    e.swing(n,ap,(0,1.0,.15),(.62,.42,.62),38)
    e.hide(n,tail)   # on foot a stub of it stands out behind
    # clasps and tassels at the hips and behind go with the cloth they sit on
    for c in('L','R'):
        x=np.flatnonzero(((e.on(n,'__S%s_'%c.lower())>.5)|(np.isin(pc,[k for k in range(60,400) if (pc==k).sum()>40 and abs(box(k)[0][1]-.93)<.012 and abs(box(k)[1][1]-.99)<.012]))&(abs(P0[:,0])>.15))&((P0[:,0]>0)==(c=='L')))
        e.follow(n,x,over)
    # the legs under the trousers would show through at the calf
    for k in e.sh:
        if 'Body' in k.split('__')[0]:e.hide(k,np.flatnonzero((e.on(k,r'Leg[12]|_[LR]_Hip')>.5)&(e.sh[k]['P0'][:,1]>.25)&(e.sh[k]['P0'][:,1]<.9)))
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
