"""Orchel (CD_021), rider version. The long turquoise skirt becomes wide riding trousers with a level hem, its two side vents sewn up; of the
Not in the pack: Orchel and Goliath are barred from every mounted class (Job.bin, CC禁止キャラ). over-skirt the side panels lie on the thighs, the front panel is shorter and lies on the saddle, the back panel ends at the seat."""
import sys
from rideredit import *
def build(out):
    e=Edit('CD_021');n='CD_021_Dress__Mat_Dress';q=e.sh[n];pc=e.pieces(n);P0=q['P0'];skirt=np.flatnonzero(pc==1)
    assert np.allclose(P0[skirt].min(0),(-.26,.13,-.24),atol=.012) and np.allclose(P0[skirt].max(0),(.26,.95,.19),atol=.012)
    # the hem hangs lower in front and behind: level it
    zc=-.0236;deg=lambda p:np.degrees(np.arctan2(np.abs(p[:,0]),p[:,2]-zc))
    hem=np.interp(deg(P0[skirt]),[4,16,28,40,52,64,76,100,112,124,136,148,160,172],[.128,.153,.169,.19,.216,.241,.252,.252,.241,.223,.195,.176,.16,.138])
    q['P'][skirt,1]=.95-(.95-P0[skirt,1])*.82/(.95-hem)
    e.trousers(n,skirt,([.13,.95],[.18,.95]),([.18,.30,.50,.70,.86],[.125,.124,.122,.115,.112]),split=.93,flat=([.55,.80],[.33,.74]),seam=True,zc=zc,
        slit=(0,[.13,.189,.247,.306,.364,.40],[81.7,82.6,83.6,84.6,85.6,87],[93.2,91.9,90.6,89.2,87.9,87],87,0))
    e.hide(n,np.flatnonzero(pc==3))   # the blue lining
    k='CD_021_keep__Mat_Dress';K=e.sh[k];pk=e.pieces(k);A=K['P0'];a=deg(A);low=A[:,1]<.86
    side=low&(a>32)&(a<139.5)&~np.isin(pk,(1,3,4))
    e.trousers(k,np.flatnonzero(side),([.60,.86],[.60,.86]),([.60,.70,.86],[.140,.134,.126]),span=(74,278),crotch=(.74,.86),shin=False,zc=zc,lift=(.004*np.isin(pk,(5,6)))[side])
    f=np.flatnonzero(low&~side&(A[:,2]>0));b=np.flatnonzero(low&~side&(A[:,2]<0))
    e.swing(k,f,(0,.86,A[f][A[f,1]>.84][:,2].max()),(.72,.48,.8),28)
    e.swing(k,b,(0,.86,A[b][A[b,1]>.84][:,2].min()),(.85,.35,.4),0)
    # from the hips down the over-skirt goes with the thighs, less so towards the middle; the front panel a little, so that it lies over them
    leg=lambda v,g:{'Jnt_C_Hip':1-g,'Jnt_L_Leg1Twist':g*smooth(A[v,0],-.05,.05),'Jnt_R_Leg1Twist':g*(1-smooth(A[v,0],-.05,.05))}
    h=np.flatnonzero((A[:,1]<1.0)&(A[:,1]>.70)&~(low&~side)&np.isin(pk,(0,1,5,6)));m=smooth(a[h],15,45)*smooth(180-a[h],15,45);e.weigh(k,h,leg(h,(1-smooth(A[h,1],.76,.98))*m))
    e.weigh(k,f,leg(f,.4*smooth(A[f,1],.88,.70)))
    e.hide(k,np.flatnonzero(np.isin(pk,(9,10,12,13))))   # ribbons beside the back panel
    print('tucked under the over-skirt',e.tuck(n,skirt,np.flatnonzero((pk==0)&((a>25)&(a<145)|(A[:,1]>.80))),low=.64,cover=k))
    # the legs under the trousers
    for s_ in e.sh:
        if 'Body' in s_.split('__')[0]:e.hide(s_,np.flatnonzero((e.on(s_,r'Leg[12]|Knee|_[CLR]_Hip')>.5)&(e.sh[s_]['P0'][:,1]>.32)&(e.sh[s_]['P0'][:,1]<.94)))
        if 'Gradation' in s_:e.hide(s_,np.arange(len(e.sh[s_]['P'])))
    e.shadow(n)
    print('faces collapsed',e.save(out));return e
if __name__=='__main__':build(sys.argv[1])
