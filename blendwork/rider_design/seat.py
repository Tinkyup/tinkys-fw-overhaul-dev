"""Behind, a rider is as deep as the game's own riders (Catania 138 mm from the hip's axis just above the seat, Benditz and Lysander 155): the back of the Great Knight's saddle stands right behind that.
A skirt, sash or coat a centimetre deeper lay in the very plane of the saddle's back and came out of it in ragged patches (Zarcone, Lyrah, Cleobulus; seen in the run, 2026-12-30). So whatever lies on
the body there - cloth, trousers and body alike, in their order - is pressed in to that depth: the outer 3 cm as they are, so that belts, straps and buckles keep off each other. What hangs further out (tails, bags) is left as it is.
python3 seat.py IN.zst CD_ID OUT.zst"""
import os,sys,re,numpy as np,zstandard
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../rider_outfits']
from rideredit import slots
# bags, scabbards, tassels and furs that hang there stay whole: these were clear of the saddle's back as they are, or are cut in the design
OFF=set('008 017 020 020y 028 029 035 043 047 048y 051y 090y 091 093 108 112 114 x07'.split());DEEP={'086':(.165,1.16,.14),'053y':(.165,1.16,.14)}   # depth, up to where, and how gently it ends: stiff straps and discs are one face each
SM=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def run(path,m,out,sex='F',deep=None,top=None,log=print,far=.215,d0=.085):
    if m[3:] in OFF:
        if path!=out:open(out,'wb').write(open(path,'rb').read())
        return
    fade=.08
    if m[3:] in DEEP:deep,top,fade=DEEP[m[3:]]
    from tview import rider
    b=rider(m,path);b.prep();V=b.V.astype(float);D=deep or (.136 if sex=='F' else .150);top=top or (1.0 if sex=='F' else 1.06)
    nm=[b.name[j] for j in b.sl];off=(b.Wt*np.array([bool(re.search('Arm|Hand|Finger|Mant|Cape|__M|Elbow|Wrist',x)) for x in nm])[b.I]).sum(1)>.2
    used=np.zeros(len(V),bool);used[b.F]=True;T=V[b.F[~off[b.F].any(1)]];bc=np.array([(x,y,5-x-y) for x in range(6) for y in range(6-x)])/5.;P=np.einsum('ij,fjk->fik',bc,T).reshape(-1,3);P=P[(P[:,2]<0)&(-P[:,2]<far)&(np.abs(P[:,0])<.26)&(P[:,1]>.74)&(P[:,1]<top+fade+.02)]
    xs,ys=np.arange(-.26,.261,.02),np.arange(.74,top+fade+.021,.02);G=np.full((len(xs),len(ys)),D)
    np.maximum.at(G,(np.round((P[:,0]+.26)/.02).astype(int).clip(0,len(xs)-1),np.round((P[:,1]-.74)/.02).astype(int).clip(0,len(ys)-1)),-P[:,2])
    from scipy.ndimage import maximum_filter,gaussian_filter,map_coordinates
    G=np.maximum(gaussian_filter(maximum_filter(G,3),1.1),D);d=-V[:,2];g=map_coordinates(G,[(V[:,0]+.26)/.02,(V[:,1]-.74)/.02],order=1,mode='nearest')
    lim=D-.35*np.clip(np.abs(V[:,0])-.10,0,None);th=np.minimum(.030,(lim-d0)*.7);r=np.where(d<=g-th,d0+(d-d0)*(lim-th-d0)/np.maximum(g-th-d0,1e-6),d-(g-lim));u=g+.018;f_=np.maximum(far,u+.02);r=np.where(d<=u,r,(u-(g-lim))+(d-u)*(f_-(u-(g-lim)))/np.maximum(f_-u,1e-3));n=np.where((d>d0)&(d<f_)&~off,np.minimum(r,d),d)
    w=SM((V[:,1]-.72)/.08)*SM((top+fade-V[:,1])/fade)*SM((.24-np.abs(V[:,0]))/.07);z=(d-n)*w
    log(m,'seat: deepest',round(float(P[(P[:,1]>.84)&(P[:,1]<top)][:,2].min()*-1000)),'mm, pressed to',round(D*1000),'moved',int((z>1e-4).sum()),'at most %.0f mm'%(z[used].max()*1000))
    raw=bytearray(zstandard.ZstdDecompressor().decompress(open(path,'rb').read(),max_output_size=1<<28));SL=slots(bytes(raw));o=0
    for n_,p,f_,at in b.sh:
        k=len(p);A=SL[n_][0]
        if 'hadow' not in n_ and A['_p0'][0]==0x518:
            a,st=A['_p0'][1:3];y=V[o:o+k].copy();y[:,2]+=z[o:o+k];y=y.astype('<f4')
            for i in np.flatnonzero(z[o:o+k]>1e-6):raw[a+st*i:a+st*i+12]=y[i].tobytes()
        o+=k
    open(out,'wb').write(zstandard.ZstdCompressor(level=5).compress(bytes(raw)))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],sys.argv[3],os.environ.get('SEX','F'))
