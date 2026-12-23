"""Title demo: is the ground flat where the demo stands its two units? (offline, map collision)

The demo stands the player at (5x, 5z) and the training enemy at (5x+5, 5z+5) for the row's 中心X/中心Z (x, z),
at the height of the map's corner grid there (raycast mask 0xb0000, see demo_heights.py). A unit sinks into
or floats over the ground when that corner height differs from the ground around it: a step or ledge next
to the corner (in game 2026-12-23: SC12_09 cell (11,15), a unit below the deck step) or a map whose grid
does not follow its battle ground (SC11_10: units in a void).

ground(model, der, p) loads the map's collision once; flat(G, x, z) samples a disc of radius R around both
corners every 0.5 m on the grid surfaces (0xb0000, the ones the game raycasts) and fails on a jump over JUMP
between neighbouring samples (a step or ledge). Combat_Height (0x1) is not used: on eight vanilla and new cells
it lies 0.25-1.25 m below the grid where the units looked grounded in the frames of 2026-12-23 (not checked
close up), so it is not taken as the visible ground."""
from demo_heights import mf0, modeldir, MAPROOT
from pathlib import Path
import numpy as np
R=2.0; STEP=0.5
_cache={}
def ground(model,der,p):
    k=(model,der,p)
    if k not in _cache:
        dd=modeldir(model) if model else None; files=sorted(dd.glob('*.mf0.zst')) if dd else []; base=model.split('/')[-1] if model else ''
        use=[f for f in files if f.name in (f'{base}.mf0.zst',f'{base}__{der}.mf0.zst',f'{base}__{p}.mf0.zst')]
        parts=[]
        for f in use:
            V,I,msk,_,_=mf0(f)
            for want in (0xb0000,0x1):
                sel=(msk&want)!=0
                if sel.any(): parts.append((want,V[I[sel,0]],V[I[sel,1]],V[I[sel,2]]))
        _cache[k]=parts
    return _cache[k]
def tops(G,want,pts):
    out=np.full(len(pts),np.nan)
    for w,A,B,C in G:
        if w!=want: continue
        lo=np.minimum(np.minimum(A,B),C); hi=np.maximum(np.maximum(A,B),C)
        for n,(x,z) in enumerate(pts):
            m=(lo[:,0]<=x+1e-6)&(hi[:,0]>=x-1e-6)&(lo[:,2]<=z+1e-6)&(hi[:,2]>=z-1e-6)
            if not m.any(): continue
            a,b,c=A[m],B[m],C[m]
            d=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]); ok=np.abs(d)>1e-12; dd=np.where(ok,d,1)
            l1=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/dd; l2=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/dd; l3=1-l1-l2
            ins=ok&(l1>=-1e-6)&(l2>=-1e-6)&(l3>=-1e-6); y=(l1*a[:,1]+l2*b[:,1]+l3*c[:,1])[ins]; y=y[y<=200]
            if len(y): out[n]=np.fmax(out[n],y.max())
    return out
JUMP=0.30
N_=int(R/STEP)
def flat(G,x,z):
    """(ok, why) for the stand cell (x, z). Unknown (None) when the offline collision has no grid hit at a
    corner: pieces placed by the map's .mapl carry their own collision, which this does not load."""
    worst=[]
    for cx,cz in ((5*x,5*z),(5*x+5,5*z+5)):
        h=tops(G,0xb0000,[(cx,cz)])[0]
        if not np.isfinite(h): return None,'no offline grid hit at (%g,%g)'%(cx,cz)
        ij=[(i,j) for i in range(-N_,N_+1) for j in range(-N_,N_+1)]
        pts=[(cx+i*STEP,cz+j*STEP) for i,j in ij]
        for want,name in ((0xb0000,'grid'),):
            y=tops(G,want,pts).reshape(2*N_+1,2*N_+1)
            dx=np.abs(np.diff(y,axis=0)); dz=np.abs(np.diff(y,axis=1))
            j=np.nanmax(np.r_[dx[np.isfinite(dx)],dz[np.isfinite(dz)],0])
            if j>JUMP: return False,'%s step %.2f m within %g m of (%g,%g)'%(name,j,R,cx,cz)
    return True,''
