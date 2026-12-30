"""The eight skirt joints Jnt_C_SkirtA0 ... H0. Every skeleton of the game has them and its riding clips move them, but 45 outfits do not use all of them on their mesh, so that a riding skirt could not hang on them.
lend(e): while a design is made they count as joints the mesh may use, behind all others; settle(L,...): in the finished file each takes the place of a joint that no longer holds anything (that of the long train, say), so the list grows by nothing."""
import struct,numpy as np
J8=['Jnt_C_Skirt%s0'%c for c in 'ABCDEFGH']
def lend(e):
    b=e.b;new=[j for j in J8 if j not in e.pal and j in b.ix];e.lent={}
    if not new:return e
    n=len(b.sl);i=np.array([b.ix[j] for j in new]);b.sl=np.r_[b.sl,i];b.inv=np.concatenate([b.inv,np.linalg.inv(b.W0[i])])
    for k,j in enumerate(new):e.pal[j]=n+k;e.names[n+k]=j;e.lent[n+k]=j
    for q in e.sh.values():q['bone']=np.array(b.name)[b.sl]
    return e
def names(e):return [e.b.name[i] for i in e.b.sl]
def settle(L,e,spans):
    """spans: (first byte, number of points, stride, offset of the joint numbers, how many) in L.vertices, per shape"""
    if not e.lent:return
    b=e.b;V=np.frombuffer(L.vertices,np.uint8).copy();old=len(b.sl)-len(e.lent);cnt=np.zeros(256,int);views=[]
    for p,n,s,o,w,wo,wn in spans:
        A=np.lib.stride_tricks.as_strided(V[p+o:],(n,w),(s,1),writeable=True);M=np.lib.stride_tricks.as_strided(V[p+wo:],(n,wn),(s,1)) if wn else None;views.append(A);u=A if M is None or wn!=w else A[M>0];cnt+=np.bincount(np.asarray(u).ravel(),minlength=256)
    used=[k for k in e.lent if cnt[k]];keep={'Jnt_C_Hip'};free=[k for k in range(b.ns) if not cnt[k] and b.name[b.sl[k]] not in keep and k>0]
    free.sort(key=lambda k:('Cloth' not in b.name[b.sl[k]],-k));rest={}
    if len(free)<len(used):   # joints of the long skirt that hold a handful of points, most of them of the shadow: these go over to what the chain hangs on
        more=sorted([k for k in range(b.ns) if k not in free and 'Cloth' in b.name[b.sl[k]] and cnt[k]<900],key=lambda k:cnt[k])[:len(used)-len(free)]
        for k in more:
            i=b.par[b.sl[k]]
            while b.name[i] not in e.pal or e.pal[b.name[i]] in more or e.pal[b.name[i]] in free or e.pal[b.name[i]]>=b.ns:i=b.par[i]
            rest[k]=e.pal[b.name[i]]
        free+=more
    assert len(free)>=len(used),(e.m,'no free places',len(free),used,sorted((int(cnt[k]),b.name[b.sl[k]]) for k in range(b.ns) if 'Cloth' in b.name[b.sl[k]]))
    m=np.arange(256,dtype=np.uint8);d=L.d;fs=bytes(d).index(b'FSKL');Q=lambda o:struct.unpack_from('<Q',d,o)[0];arr,sl,inv=Q(fs+16),Q(fs+24),Q(fs+32);gone=[]
    for k in range(old,256):m[k]=0
    for k,t in rest.items():m[k]=t
    for k,f in zip(used,free):
        m[k]=f;a,z=int(b.sl[f]),b.ix[e.lent[k]];assert struct.unpack_from('<h',d,arr+96*a+0x2c)[0]==f and struct.unpack_from('<h',d,arr+96*z+0x2c)[0]==-1
        struct.pack_into('<h',d,arr+96*a+0x2c,-1);struct.pack_into('<h',d,arr+96*z+0x2c,f);struct.pack_into('<H',d,sl+2*f,z);struct.pack_into('<12f',d,inv+48*f,*np.linalg.inv(b.W0[z])[:3].ravel());gone.append(b.name[a])
    for A in views:A[:]=m[A]
    L.vertices[:]=V.tobytes();L.palette=[next(({f:e.lent[k]}[f] for k,f in zip(used,free) if f==i),x) for i,x in enumerate(L.palette)];print('  skirt joints',[e.lent[k][-2] for k in used],'in the place of',gone,'which held',sum(int(cnt[k]) for k in rest),'points');return {b.ix[g] for g in gone}
