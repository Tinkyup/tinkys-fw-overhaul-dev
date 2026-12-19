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

def pack_axis(vec,sign):
    bits=np.rint(vec*511).astype(np.int32)&1023
    word=bits[:,0]|bits[:,1]<<10|bits[:,2]<<20
    return (word.astype('<u4')|np.asarray(sign,'<u4')<<30).view('u1').reshape(-1,4)

def refit_frames(buf,old,faces):
    # Rotate each authored tangent frame with its area-weighted one-ring.
    # Preserve normal splits, tangent handedness and the original engraving.
    def directions(p):
        a,b,c=p[faces].transpose(1,0,2).astype(float)
        total=np.zeros_like(p,dtype=float)
        n=np.cross(b-a,c-a)
        for col in faces.T:np.add.at(total,col,n)
        return total/np.linalg.norm(total,axis=1,keepdims=True).clip(1e-15)
    before,after=directions(old),directions(coords(buf))
    axis=np.cross(before,after)
    dot=(before*after).sum(1)
    changed=(np.linalg.norm(axis,axis=1)>1e-5)&(dot>-.999999)
    z=axis[changed]
    for i in (28,32):
        raw=buf[changed,i:i+4].copy().view('<u4').ravel()
        v=(((raw[:,None]>>np.array([0,10,20]))+512)%1024-512)/511.
        w=np.cross(z,v)
        out=v+w+np.cross(z,w)/(1+dot[changed,None])
        buf[changed,i:i+4]=pack_axis(out.clip(-1,1),raw>>30)

def hip_fit(x,y,z):
    # Ease the waist in at the sides and keep the depth over the train.
    f=np.clip((y-.68)/.10,0,1)*np.clip((1.028-y)/.10,0,1)
    return x*(1-.14*f),y,z+.15*f*(z+.016)

def train_weights(d,buf):
    # Sample at matching height and angle on the inner wrap. A plain
    # nearest vertex can be several rings lower on the flared outer skirt.
    train=vert(d,3)
    q=coords(buf).copy()
    a=q[:,[0,2]]+[0,.019]
    a/=np.linalg.norm(a,axis=1,keepdims=True).clip(.1)
    f=np.clip((q[:,1:2]-.58)/.15,0,1)
    q[:,[0,2]]+=f*(a*[.17,.12]+[0,-.019]-q[:,[0,2]])
    dist,near=cKDTree(coords(train)).query(q,k=14)
    scores=np.zeros((len(buf),len(slots(d))))
    np.add.at(scores,(np.arange(len(buf))[:,None,None],train[:,36:40][near]),
              train[:,:16].view('<f4')[near]/(.01+dist[:,:,None])**2)
    best=np.argsort(-scores,axis=1)[:,:4]
    mass=np.take_along_axis(scores,best,1)
    buf[:,36:40]=best
    buf[:,:16].view('<f4')[:]=mass/mass.sum(1,keepdims=True)
    return buf

def armour(k,d,donor):
    # Label connected pieces by first sorted position on the locked donor.
    # Keep each complete shell, no open triangle cuts through decorative edges.
    ids={'x04':[4,343,123,6586,1561,1200,6619,6923,1277,6560,1689,1680,6313],
         'x07':[3,2742,6499,4862],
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
    if k=='x07':
        # Hidden closure across the class skirt goes straight through the
        # waist on an open wrap. Remove the cap, retaining its perimeter.
        cap=(group==3)&(p[t,1].max(1)>.85)&(p[t,1].max(1)<.87)
        assert cap.sum()==23
        selected &= ~cap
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
        # The personal wrap already has a belt and side feathers. Drape
        # just the open fan outside its hip section, with the train inside.
        fan=g==3
        u,v=x[fan],z[fan]+.016
        drop=.94-y[fan]
        r=np.hypot(u/.221,v/.171)
        # Keep relief between the overlapping blade edges. Projecting
        # everything to the same cylinder causes coincident faces.
        scale=np.maximum(.82,.28+(.897+.53*drop)/r)
        xyz[fan,0]=u*scale
        xyz[fan,2]=v*scale-.019
        xyz[fan,1]=.887-drop*(.71-.30*np.clip((v+.39)/.65,0,1))
        xyz[fan]=np.column_stack(hip_fit(*xyz[fan].T))
        jewel=g==2742
        # Bow the chest ornament around the lower edge of the bodice.
        # The two braids sweep inwards above the top points.
        xyz[jewel,0]*=.68
        h=1.18+(y[jewel]-1.288)*.51
        xyz[jewel,1]=h
        xyz[jewel,2]=(.114+.27*(z[jewel]-.10)-.018*(xyz[jewel,0]/.09)**2
                      +.038*np.clip((h-1.141)/.05,0,1)+.22*(h-1.125))
        shoulder=g==6499
        # Angle the Apsaras leaf over the bow arm without the personal ruff.
        c,s=np.cos(.76),np.sin(.76)
        leaf=(xyz[shoulder]-[.177,1.345,-.024])*[.92,1,.82]
        xyz[shoulder]=leaf@np.array([[c,s,0],[-s,c,0],[0,0,1]])*1.09+[.32,1.325,-.055]
    else:
        # Seat the clasps beyond the stole and widen the outer epaulettes.
        shoulder=y>1.2
        xyz[shoulder,0]*=1.12
        xyz[shoulder,1]+=.026
        xyz[shoulder,2]+=.023
        hip=(y>.65)&~shoulder
        xyz[hip,2]*=1.22
        xyz[hip,0]*=1.10
        # Rest the arm guards on the close-cut sleeve.
        arm=np.isin(g,[35,6932])
        xyz[arm,1]-=.047
        xyz[arm,0]*=.974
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
        patch[fan]=train_weights(d,patch[fan])
        # Sweep the outer edge around the long plait in the 312 bow idle.
        # Keep the weight sample on the unflared ring.
        q=(xyz[fan]-[.199,.815,.096])/[.095,.085,.115]
        xyz[fan]+=np.exp(-(q*q).sum(1))[:,None]*[.035,0,-.015]
        def follow(mask,src,radius):
            dist,ii=cKDTree(coords(src)).query(xyz[mask],k=10)
            mix=np.zeros((mask.sum(),len(host)))
            np.add.at(mix,(np.arange(mask.sum())[:,None,None],src[:,36:40][ii]),
                      src[:,:16].view('<f4')[ii]/(radius+dist[:,:,None])**2)
            best=np.argsort(-mix,axis=1)[:,:4]
            mass=np.take_along_axis(mix,best,1)
            inds[mask]=best
            wt[mask]=mass/mass.sum(1,keepdims=True)
        # The chest flower spans three moving sections of the torso.
        follow(jewel,np.vstack([orig,vert(d,0)]),.007)
        # Arch the upper petals over the moving edge of the crossed laces.
        xyz[jewel,2]+=.0075*np.exp(-((xyz[jewel,1]-1.15)/.031)**2)
        # Seat the leaf on the actual shoulder. Exclude the deleted cloth.
        skin=vert(d,0)[np.unique(bfres_shapes(d)[0][3])]
        follow(shoulder,skin,.01)
    assert np.allclose(wt.sum(1),1,atol=.01)
    refit_frames(patch,p[used],idx.reshape(-1,3))
    uv(patch)[:,1]=.5+.5*uv(patch)[:,1]
    return patch,idx.reshape(-1,3)

def panels(p,t,tex):
    # Classify lower-detail vertices by both position and atlas island.
    # The front vestments and mantle overlap at their attachment points.
    ids=np.zeros(len(p),int)
    ids[t]=parts(p,t)[:,None]
    ref=np.unique(t)
    q=np.c_[p,tex*1.5]
    missing=np.setdiff1d(np.arange(len(p)),ref)
    ids[missing]=ids[ref[cKDTree(q[ref]).query(q[missing])[1]]]
    return ids

def tailor(k,d):
    # Seat the foot inside the shoe while leaving the ankle joint and
    # toe animation intact. Blade sandals are open, Apsaras heels rise at the back.
    feet=vert(d,0)
    foot=coords(feet)
    before=foot.copy()
    x,y,z=before.T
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
        foot[:,2]+=.026*w*np.clip(-z/.055,0,1)
    def frames(i,buf,prior):
        mesh=Q(d,sh(d,i)+24)
        lod=[]
        for j in range(5):
            m=mesh+j*56
            assert I(d,m+40)==1
            f=np.frombuffer(d,'<u2',I(d,m+44),pool(d)+I(d,m+32))
            lod.append(f.astype(int).reshape(-1,3)+I(d,m+48))
        refit_frames(buf,prior,np.vstack(lod))
    frames(0,feet,before)
    for i,(name,p,tex,t,a) in enumerate(bfres_shapes(d)):
        if not name.endswith('__Mat_Dress') or name.startswith('Shadow'):continue
        buf=vert(d,i)
        assert np.allclose(coords(buf),p)
        g=panels(p,t,tex) if k!='x07' else None
        uv(buf)[:,1]*=.5
        x,y,z=p.copy().T
        xyz=coords(buf)
        if k=='x07' and i==1:
            # Gather the long side sprays above the fan. Keep the central
            # embroidery, anklets and the independent white train in place.
            side=np.clip((abs(x)-.15)/.055,0,1)
            xyz[:,1]+=side*np.clip((1.04-y)*.72,0,.26)*np.clip((y-.58)/.09,0,1)
        if k=='x04' and i==1:
            # Keep the sun on the spine. Taper both wings clear of the
            # bracers while leaving the original centre fold vertical.
            w=(g==1)*np.clip((1.36-y)/1.12,0,1)
            xyz[:,1]+=w*(.34+.21*x*x)
            xyz[:,0]*=1-.47*w
            xyz[:,2]*=1-.21*w
            # Recess only the outer folds behind the elbow sweep.
            edge=(g==1)*np.clip((abs(xyz[:,0])-.16)/.24,0,1)*np.clip((1.52-xyz[:,1])/.32,0,1)
            xyz[:,0]*=1-.2*edge
            xyz[:,2]-=.07*edge
            w=(g==756)*np.clip((.91-y)/.58,0,1)
            xyz[:,1]+=w*(.105-.21*x)
            xyz[:,0]*=1-.13*w
            xyz[g==1960,2]+=.023
            tabs=np.isin(g,[875,1403,2142,2648,3122])
            xyz[:,2]+=tabs*.066*np.clip((1.03-y)/.111,0,1)
        if k=='x06':
            # The central gold stripe shares the mantle's cut, including
            # its depth. Side points lift higher to frame the greaves.
            back=(g==843) if i==1 else (g==0)
            w=back*np.clip((1.29-y)/1.24,0,1)
            xyz[:,1]+=w*(.395+.48*abs(x))
            xyz[:,0]*=1-.24*w
            xyz[:,2]*=1-.32*w
            if i==1:
                w=(g==278)*np.clip((.94-y)/.70,0,1)
                xyz[:,1]+=w*(.13+.57*abs(x))
                xyz[:,0]*=1-.15*w
                w=(g==2)*np.clip((1.22-y)/.61,0,1)
                xyz[:,1]+=.23*w*np.clip((.39-abs(x))/.13,0,1)
                # Close the bell around each arm.
                arm=w*np.clip((abs(x)-.34)/.16,0,1)
                xyz[:,2]+=(.005-z)*.61*arm
                xyz[:,1]+=(1.64-.91*abs(x)-y)*.73*arm
        frames(i,buf,np.column_stack([x,y,z]))

# Unoccupied regions of the donor atlases, in 512-unit coordinates.
cloth={'x04':[(10,99,286,272),(303,99,447,272)],
       'x06':[(8,8,88,338),(99,8,181,134)],
       'x07':[(8,12,305,105)]}

def drape(k,d,raw,patch,add):
    """Loft fitted front panels and a closed scalloped peplum on the personal rig."""
    host=slots(d)
    def panel(box,p,anchor):
        nonlocal patch,add
        nr,nc=p.shape[:2]
        v,u=np.mgrid[0:1:nr*1j,0:1:nc*1j]
        x0,y0,x1,y1=box
        buf=np.zeros((nr*nc,48),'u1')
        coords(buf)[:]=p.reshape(-1,3)
        uv(buf)[:]=np.c_[((x0+u*(x1-x0))/512).ravel(),(.5+(y0+v*(y1-y0))/1024).ravel()]
        buf[:,44:]=[128,128,0,255]
        def unit(q):return q/np.linalg.norm(q,axis=2,keepdims=True)
        down,across=np.gradient(p,axis=(0,1))
        if anchor=='belt':
            across[:,0]=across[:,-1]=(across[:,0]+across[:,-1])*.5
        buf[:,28:32]=pack_axis(unit(np.cross(down,across)).reshape(-1,3),1)
        buf[:,32:36]=pack_axis(unit(across).reshape(-1,3),3)
        wt=buf[:,:16].view('<f4')
        if anchor=='belt':
            train_weights(raw,buf)
        else:
            # Blend neighbouring weights on the corresponding underlying
            # surface. Exclude loose chains, sleeve ends and cloak.
            source=vert(d,0 if anchor=='chest' else 1)
            if anchor=='skirt':
                _,pos,tex,t,_=bfres_shapes(raw)[1]
                group=panels(pos,t,tex)
                source=source[group==(756 if k=='x04' else 278)]
            dist,ii=cKDTree(coords(source)).query(coords(buf),k=12)
            mix=np.zeros((len(buf),len(host)))
            np.add.at(mix,(np.arange(len(buf))[:,None,None],source[:,36:40][ii]),
                      source[:,:16].view('<f4')[ii]/(.035+dist[:,:,None])**2)
            best=np.argsort(-mix,axis=1)[:,:4]
            mass=np.take_along_axis(mix,best,1)
            buf[:,36:40]=best
            wt[:]=mass/mass.sum(1,keepdims=True)
        a=np.arange(len(buf)).reshape(nr,nc)[:-1,:-1].ravel()+len(patch)
        add=np.vstack([add,np.c_[a,a+nc,a+1],np.c_[a+1,a+nc,a+nc+1]])
        patch=np.vstack([patch,buf])
    v,u=np.mgrid[0:1:21j,-1:1:41j]
    if k=='x04':
        # Side-tied Blade wrap with a raised sword-side corner.
        theta=1.36*u-.22-.17*np.maximum(u,0)**8*v
        x=(.234+.034*v)*np.sin(theta)
        y=.944-v*(.36+.158*u+.065*np.cos(2.5*u)-.138*u**8)-.024*np.cos(theta)
        z=(.207+.022*v+.004*np.sin(5*theta))*np.cos(theta)-.014
        z+=.012*np.sin(np.pi*v)*np.cos(4*theta)
        panel(cloth[k][0],np.dstack([x,y,z]),'skirt')
        # Curved bandolier, tucked beneath the sun pendant and sash.
        x=-.165+.288*v+.064*u
        y=1.493-.343*v+.042*u
        z=.149-.043*np.clip((y-1.40)/.09,0,1)-.092*(x/.20)**2+.005*np.cos(4*u)
        panel(cloth[k][1],np.dstack([x,y,z]),'chest')
    elif k=='x06':
        # Hammer-shaped tabard between the two plaques, diamond tip
        # aligned with the personal robe and the clasp above.
        x=u*(.079+.033*v+.018*np.cos(2*np.pi*v))
        y=.94-v*(.546-.105*abs(u))
        z=.113+.062*np.clip(3*v-.16,0,1)-.014*u*u+.004*np.cos(3*np.pi*u)
        panel(cloth[k][0],np.dstack([x,y,z]),'skirt')
        x=u*(.18-.07*v)
        y=1.469-.278*v-(.079+.018*v)*(1-abs(u))
        z=.174-.057*u*u+.013*(1-v)-.012*v
        panel(cloth[k][1],np.dstack([x,y,z]),'chest')
    else:
        v,u=np.mgrid[0:1:9j,-1:1:113j]
        theta=np.pi*u
        petal=np.cos(14*theta)
        r=v*(1.26-.26*v)
        x=(.167+.101*r)*np.sin(theta)
        y=1.007-.149*v-.018*v*petal
        z=(.133+.081*r)*np.cos(theta)-.012
        x,y,z=hip_fit(x,y,z)
        # Follow the fan's flare without raising the scallop into the braid.
        x+=.003*np.exp(-((x-.21)/.075)**2-((z-.04)/.08)**2)*v
        panel(cloth[k][0],np.dstack([x,y,z]),'belt')
    return patch,add

def combine(k,raw,donor):
    d=bytearray(raw)
    patch,add=armour(k,d,donor)
    tailor(k,d)
    patch,add=drape(k,d,raw,patch,add)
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
    if k=='x07':
        _,p,tex,faces,_=bfres_shapes(raw)[1]
        ruff=panels(p,faces,tex)==209
    for l in range(5):
        m=mesh+l*56
        assert H(d,m+52)==1 and I(d,m+40)==1
        a=base+I(d,m+32)
        idx=np.frombuffer(d,'<u2',I(d,m+44),a).astype(int)+I(d,m+48)
        if k=='x07':
            tri=idx.reshape(-1,3)
            cut=ruff[tri]
            assert np.array_equal(cut.any(1),cut.all(1))
            assert cut.all(1).sum()==[2504,2316,1952,772,300][l]
            idx=tri[~cut.all(1)].ravel()
        used,idx=np.unique(idx,return_inverse=True)
        if l==0:patch_start=len(used)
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
    assert np.allclose(vert(d,1)[patch_start:][:len(patch)],patch)
    return d
