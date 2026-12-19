"""Fit selected armour panels onto personal rigs. Preserve personal simulation bones."""
import numpy as np,struct
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from bfresw import I,Q,H,bfres_shapes,bfres_check
from braids import skl

def put(d,p,v):struct.pack_into('<I',d,p,v)
def sh(d,i):return Q(d,Q(d,40)+40)+96*i
def pool(d):return Q(d,Q(d,0xb0)+8)
def slots(d):
    a=d.index(b'FSKL')
    names=skl.bones(d)[0]
    return [names[i]['name'] for i in np.frombuffer(d,'<u2',H(d,a+58),Q(d,a+24))]
def parts(p,t):
    u,inv=np.unique(np.rint(p*10000),axis=0,return_inverse=True)
    tri=inv.ravel()[t]
    _,g=connected_components(coo_matrix((np.ones(t.size),(tri.ravel(),np.roll(tri,1,1).ravel())),shape=(len(u),len(u))),directed=False)
    return g[tri[:,0]]
def vert(d,i):
    v=Q(d,sh(d,i)+16)
    assert d[v+77]==1 and I(d,Q(d,v+56))==48
    return np.frombuffer(d,'u1',I(d,v+80)*48,pool(d)+I(d,v+72)).reshape(-1,48)
def coords(buf):return buf[:,16:28].view('<f4')
def uv(buf):return buf[:,40:44].view('<f2')

def armour(k,d,donor):
    # Label connected pieces by first sorted position on the locked donor.
    # Keep each complete shell, no open triangle cuts through decorative edges.
    ids={'x04':[4,343,123,6586,1561,1200,6619,6923,1277,6560,1689,1680,6313],
         'x07':[3,1956,2742,6499,40,9975,1362,6911,3812,4862],
         'x06':[419,4182,4676,316,341,5025,4678,412,117,6447,108,6269,35,6932]}
    shoes={'x04':[5766,2955,6396,3195,4150,5929,4045,6334],
           'x07':[2490,5725,5827,3702,2629,6763],
           'x06':[1424,3986,1461,3991,1534,4030,1418,3987,2327,4483,
                  1068,3722,1183,3796,1086,3735,3911,1241]}
    ids[k]+=shoes[k]
    i=next(j for j,r in enumerate(bfres_shapes(donor)) if '_Dress__' in r[0])
    name,p,tex,t,a=bfres_shapes(donor)[i]
    assert all(a[n][1].shape[1]==l for n,l in [('_p0',32),('_i0',12),('_w0',48),('_u0',8)])
    group=parts(p,t)
    assert set(ids[k])<=set(group)
    selected=np.isin(group,ids[k])
    used,idx=np.unique(t[selected],return_inverse=True)
    patch=vert(donor,i)[used].copy()
    assert np.allclose(coords(patch),p[used]) and np.allclose(uv(patch),tex[used])
    which=np.zeros(len(p),int)
    which[t]=group[:,None]
    g=which[used]
    xyz=coords(patch)
    x,y,z=xyz.T.copy()
    if k=='x04':
        # Remove the off-hand shoulder tier. Lift the sword-side plate over the cape.
        keep=~np.isin(group,[6586,6619,6923])
        idx=idx.reshape(-1,3)[keep[selected]]
        shoulder=y>1.42
        xyz[shoulder,1]+=.032
        xyz[shoulder,2]+=.021
        hip=(y<1.12)&(y>.7)
        hip&=abs(x)<.35
        xyz[hip,0]*=1.09;xyz[hip,2]*=1.15
        xyz[hip,1]+=.035
    elif k=='x07':
        # Short graduated fan over the long wrap. Raise the front to keep
        # the pink embroidered diagonal visible. Leave the back train long.
        fan=g==3
        xyz[fan,0]*=.82
        xyz[fan,1]+=.10*np.clip((y[fan]-.40)/.39,0,1)
        xyz[fan,1]+=((.94-y)*(.21+.31*np.clip((z+.38)/.58,0,1)))[fan]
        xyz[fan,2]*=.94
        xyz[fan,2]*=1-.29*np.clip((y[fan]-.52)/.36,0,1)
        jewel=g==2742
        xyz[jewel,2]+=.022
        xyz[g==6499,1]+=.035
        xyz[g==6499,2]+=.024
    else:
        # Seat the clasps beyond the stole and widen the outer epaulettes.
        shoulder=y>1.2
        xyz[shoulder,0]*=1.12
        xyz[shoulder,1]+=.026
        xyz[shoulder,2]+=.023
        hip=(y>.65)&~shoulder
        xyz[hip,2]*=1.22
        xyz[hip,0]*=1.10
    shoe=np.isin(g,shoes[k])
    if k=='x04':
        strap=shoe&~np.isin(g,[5766,2955])
        xyz[strap,1]+=.023*np.clip((y[strap]-.025)/.036,0,1)
        xyz[shoe,0]*=1.045
        xyz[shoe,2]*=1.03
    if k=='x07':
        xyz[shoe,0]*=1.035
        xyz[shoe,2]*=1.055
    if k=='x06':
        xyz[shoe,0]*=1.04
    assert min(xyz[shoe,1])>-.015 and min(xyz[shoe,1])<.01
    # Remap palette indices by joint. If a donor garment chain has no
    # counterpart, transfer the host's local skirt weights spatially.
    orig=vert(d,1)
    host=slots(d)
    names=slots(donor)
    near=cKDTree(coords(orig)).query(xyz)[1]
    inds=patch[:,36:40]
    wt=patch[:,:16].view('<f4')
    remap=np.array([host.index(n) if n in host and 'ClothCD' not in n else -1 for n in names])
    mapped=remap[inds]
    for side in 'LR':
        tassel='Jnt_'+side+'_ClothCD1__L'+side.lower()+'_00'
        if tassel in names:mapped[(inds==names.index(tassel))&shoe[:,None]]=host.index('Jnt_'+side+'_Leg2')
    fallback=((mapped<0)&(wt>0)).any(1)
    assert not fallback[shoe].any(), set(np.array(names)[inds[shoe][wt[shoe]>0]])-set(host)
    if k=='x07':fallback|=g==3
    inds[:]=mapped.clip(min=0)
    inds[fallback]=orig[near[fallback],36:40]
    wt[fallback]=orig[near[fallback],:16].view('<f4')
    if k=='x07':
        # Interpolate on the actual personal train. Matching vertices at UV
        # seams get identical weights. Mix matching joints before truncation.
        train=vert(d,3)
        fan=np.flatnonzero(g==3)
        distance,nearest=cKDTree(coords(train)).query(xyz[fan],k=10)
        weights=1/(.002+distance)**2
        score=np.zeros((len(fan),len(host)))
        np.add.at(score,(np.arange(len(fan))[:,None,None],train[:,36:40][nearest]),
                  train[:,:16].view('<f4')[nearest]*weights[:,:,None])
        best=np.argsort(-score,axis=1)[:,:4]
        mass=np.take_along_axis(score,best,1)
        inds[fan]=best
        wt[fan]=mass/mass.sum(1,keepdims=True)
    assert np.allclose(wt.sum(1),1,atol=.01)
    uv(patch)[:,1]=.5+.5*uv(patch)[:,1]
    return patch,idx.reshape(-1,3)

def tailor(k,d):
    # Seat the foot inside the shoe while leaving the ankle joint and
    # toe animation intact. Blade sandals are open, Apsaras heels rise at the back.
    foot=coords(vert(d,0))
    x,y,z=foot.T.copy()
    w=np.clip((.145-y)/.094,0,1)
    if k=='x04':
        foot[:,1]+=(.019-.17*y)*w
        foot[:,2]+=.008*w
        foot[:,0]-=.10*(x-np.sign(x)*.107)*w
    if k=='x07':
        foot[:,1]+=w*(.018+.037*np.clip((.115-z)/.15,0,1))
        foot[:,0]-=.26*(x-np.sign(x)*.088)*w
        foot[:,2]*=1-.17*w
    if k=='x06':
        w=np.clip((.42-y)/.29,0,1)
        foot[:,0]-=.41*(x-np.sign(x)*.105)*w
        foot[:,1]+=.028*np.clip((.105-y)/.085,0,1)
        foot[:,2]*=1-.29*w
    for i,(name,p,_,t,a) in enumerate(bfres_shapes(d)):
        if not name.endswith('__Mat_Dress') or name.startswith('Shadow'):continue
        buf=vert(d,i)
        assert np.allclose(coords(buf),p)
        uv(buf)[:,1]*=.5
        x,y,z=p.T
        # Cut the cape on the weapon side and reveal the class hip plates.
        xyz=coords(buf)
        if k=='x06':
            w=np.clip((1.48-y)/.44,0,1)*np.clip((abs(x)-.15)/.15,0,1)
            xyz[:,0]*=1-w*.20*np.clip((1.18-y)/.32,0,1)
            xyz[:,1]+=.22*w*np.clip((1.04-y)/.4,0,1)
            if i==1:
                # Border of the two hanging stole ends.
                w=np.clip((z-.13)/.045,0,1)*np.clip((1.29-y)/.57,0,1)
                xyz[:,1]+=.16*w

def combine(k,raw,donor):
    d=bytearray(raw)
    patch,add=armour(k,d,donor)
    tailor(k,d)
    r,s=bfres_check(d)
    _,base,n,_,_=s[1]
    assert len(s)==5 and base==pool(d) and base+n==s[2][1]
    # Append new index and vertex buffers, retaining each original LOD.
    # Alignment leaves the following relocation sections page aligned.
    index=bytearray()
    vertices=bytearray()
    orig=vert(d,1)
    v=Q(d,sh(d,1)+16)
    mesh=Q(d,sh(d,1)+24)
    for l in range(5):
        m=mesh+l*56
        assert H(d,m+52)==1 and I(d,m+40)==1
        a=base+I(d,m+32)
        idx=np.frombuffer(d,'<u2',I(d,m+44),a).astype(int)+I(d,m+48)
        used,idx=np.unique(idx,return_inverse=True)
        assert len(used)+len(patch)<65536
        ix=np.r_[idx.ravel(),add.ravel()+len(used)].astype('<u2')
        put(d,m+32,n+len(index));put(d,m+44,len(ix));put(d,m+48,len(vertices)//48)
        put(d,Q(d,m)+4,len(ix));put(d,Q(d,m+24),ix.nbytes)
        index+=ix.tobytes();index+=bytes(-len(index)%8)
        vertices+=orig[used].tobytes()+patch.tobytes()
    index+=bytes(-len(index)%4096)
    vertices+=bytes(-len(vertices)%4096)
    inc=len(index)+len(vertices)
    for i in range(H(d,Q(d,40)+106)):
        a=Q(d,sh(d,i)+16)
        if a!=v:put(d,a+72,I(raw,a+72)+len(index))
    count=I(d,Q(d,v+48))
    assert count==len(orig)*48
    put(d,v+72,s[3][1]-base+len(index))
    size=(I(d,mesh+4*56+48)+len(used)+len(patch))*48
    put(d,Q(d,v+48),size);put(d,v+80,size//48)
    put(d,Q(d,176)+4,I(d,Q(d,176)+4)+inc)
    for j,(_,start,size,head,num) in enumerate(s):
        pos=r+16+j*24
        if j in (1,2):put(d,pos+12,size+(len(index) if j==1 else len(vertices)))
        if j>=2:put(d,pos+8,start+(len(index) if j==2 else inc))
        if j<3:continue
        for l in range(head,head+num):
            p,nr,nc,skip=struct.unpack_from('<IHBB',d,r+16+24*len(s)+l*8)
            for a in range(nr):
                for b in range(nc):
                    off=p+8*(a*(nc+skip)+b)
                    if Q(d,off):
                        assert start<=Q(d,off)<start+size
                        struct.pack_into('<Q',d,off,Q(d,off)+inc)
    put(d,24,r+inc);put(d,28,len(d)+inc);put(d,r+4,r+inc)
    d=d[:base+n]+index+d[base+n:s[3][1]]+vertices+d[s[3][1]:]
    assert np.allclose(vert(d,1)[len(np.unique(bfres_shapes(raw)[1][3])):][:len(patch)],patch)
    return d
