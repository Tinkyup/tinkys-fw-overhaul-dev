"""Puts a designed riding bottom (kit.Garment) into the outfit's game file: write(g, out).
The pictures become 2048 x 4096: the outfit's own above, bit for bit, the new sheet below. Vertex and index lists of every shape and detail level are built anew: what is hidden goes, the new parts
join the dress shape at every detail level and the shadow. battle_fit12.Layout keeps the rest of the file (skeleton, names, relocations)."""
import os,sys,struct,zlib
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE,HERE+'/../../native12',HERE+'/../../p1rec',HERE+'/../../capework']
from kit import *
import battle_fit12 as BF
from battle_fit12 import Layout,at,short,pad,put
from armour import sh
from refine import refine
FINE=os.environ.get('FINE','1')=='1'
ASTC=os.environ.get('ASTC','/tmp/rd/astc')
def encode(img,srgb):
    """ASTC 8x8 blocks [h/8, w/8, 16] of an RGBA picture"""
    if ASTC not in sys.path:sys.path.append(ASTC)
    from astc_encoder import ASTCConfig,ASTCContext,ASTCImage,ASTCProfile,ASTCSwizzle,ASTCType
    h,w=img.shape[:2];c=ASTCContext(ASTCConfig(ASTCProfile.LDR_SRGB if srgb else ASTCProfile.LDR,8,8,1,quality=60.));d=c.compress(ASTCImage(ASTCType.U8,w,h,data=np.ascontiguousarray(img).tobytes()),ASTCSwizzle.from_str('rgba'));return np.frombuffer(d,np.uint8).reshape(h//8,w//8,16)
def half2(a):
    h,w=a.shape[:2];return cv2.resize(a,(max(1,w//2),max(1,h//2)),interpolation=cv2.INTER_AREA)
def fabric(g,raw_):
    """the picture file with the second sheet under the first"""
    bx=BF.bntx(raw_);new={b'BC':g.sheet[0],b'NM':g.sheet[1],b'MU':g.sheet[2]}
    for t in bx['texs']:
        if t.name[:-2]!=g.m.encode()+b'_':continue   # CD_024_A_BC and the like belong to a material of their own
        ch=t.name[-2:];bc7=t.fmt>>8==0x20;old=[] if bc7 else [B.level_blocks(t,l).copy() for l in range(t.mips)];full=X.rgb(t);N=t.w;M=t.h
        if bc7:   # CD_103's are BC7: written as ASTC 8x8 like all the others
            assert struct.unpack_from('<I',t.brti,0x1c)[0]==t.fmt and t.bhlog==4;t.fmt=0x3400|t.fmt&255;struct.pack_into('<I',t.brti,0x1c,t.fmt)
        assert M in(N,2*N) and N in(S//2,S,2*S) and t.fmt>>8==0x34,(t.name,t.w,t.h,hex(t.fmt))
        low=new.get(ch);low=np.zeros_like(full) if low is None else cv2.resize(low,(N,M),interpolation=cv2.INTER_AREA if N<S else cv2.INTER_CUBIC) if (N,M)!=(S,S) else low   # CD_x06, CD_x07: 2048 x 4096 of their own
        full_mips=int(np.log2(M))+2;im=np.vstack([full,low]);t.w,t.h=N,2*M;t.brti.extend(bytes(8*(full_mips-t.mips)));t.mips=full_mips;t.rel=[];size=0
        for l in range(t.mips):
            _,_,w,h,bh=B.level_geom(t,l);t.rel.append(size);size+=((w+3)//4)*((h+8*bh-1)//(8*bh))*512*bh
        t.size=size;t.data=bytes(size);struct.pack_into('<H',t.brti,0x16,t.mips);struct.pack_into('<II',t.brti,0x24,t.w,t.h);put(t.brti,0x50,size)
        for l in range(t.mips):
            w,h,W,H,_=B.level_geom(t,l)
            if l:im=half2(im)
            n=M>>l
            if n>=8 and l<len(old):b=np.concatenate([old[l],encode(np.pad(im[n:],((0,0),(0,8*W-w),(0,0)),mode='edge'),t.fmt&255==6)])
            else:b=encode(np.pad(im,((0,8*H-h),(0,8*W-w),(0,0)),mode='edge'),t.fmt&255==6)
            t.data=B.put_level_blocks(t.data,t,l,b)
    old=sys.modules.get('resdic')
    try:sys.modules['resdic']=BF.mv.resdic;return B.bntx_build(bx)
    finally:
        if old:sys.modules['resdic']=old
W_={0x519:(4,'<f4'),0x518:(3,'<f4'),0x517:(2,'<f4'),0x115:(4,'<u2'),0x112:(2,'<u2'),0x109:(2,'u1'),0x10b:(4,'u1')}
def wpack(f,w):
    n,t=W_[f];w=w[:,:n]/w[:,:n].sum(1,keepdims=True)
    if t=='<f4':return w.astype(t).view('u1').reshape(len(w),-1)
    m=65535 if t=='<u2' else 255;q=np.round(w*m).astype(int);q[:,0]+=m-q.sum(1);return q.astype(t).view('u1').reshape(len(w),-1)
def upack(f,uv):
    return {0x512:lambda x:x.astype('<f2'),0x112:lambda x:np.round(x.clip(0,1)*65535).astype('<u2'),0x517:lambda x:x.astype('<f4')}[f](uv).view('u1').reshape(len(uv),-1)
def uread(f,b):
    b=np.ascontiguousarray(b);return b[:,:4].copy().view('<f2').astype(float) if f==0x512 else b[:,:4].copy().view('<u2')/65535. if f==0x112 else b[:,:8].copy().view('<f4').astype(float)
OWN=('Mat_Dress','Mat_Far')   # read in CD_100.matb: Mat_Far shows the outfit's own pictures; Mat_CDJewel (CD_104, CD_113) those of a DA_ file. The other materials are not looked up yet
def shapes_with_sheet(g):
    """the shapes that use the outfit's own sheet: all but the bare body and its shade"""
    return [n for n in g.e.sh if n.split('__')[-1] in OWN]
def write(g,out,level=9):
    g._firm();tmp='/tmp/%s.design.%d.zst'%(g.m,os.getpid());g.e.save(tmp);raw_=B.zread(tmp);os.remove(tmp);L=Whole(raw_,next(iter(slots(raw_))).split('_Body')[0].split('_Dress')[0]);d=L.d;S_=slots(raw_);base=Q(raw_,Q(raw_,0xb0)+8);names=list(S_);sheet=shapes_with_sheet(g);stat={}
    from joints8 import names as names8,settle;pal=names8(g.e);k0_=set(range(g.e.b.ns,len(pal)-len(g.e.lent)));spans=[];pix={};[pix.setdefault(b,i) for i,b in enumerate(pal) if i not in k0_]
    for s_ in 'LR':   # a skirt to the ground: the outfit's own mesh never used the thigh joint, its twist joint turns with it
        for x_ in ('Leg1','Leg2'):
            k_='Jnt_%s_%s'%(s_,x_);t_=next((z for z in pix if z.startswith(k_)),None)
            if k_ not in pix and t_:pix[k_]=pix[t_];print(g.m,k_,'->',t_)
    for j,n in enumerate(names):
        A,nv,LV=S_[n];o=sh(d,j);v=Q(d,o+16);assert d[v+77]==1;stride=I32(d,Q(d,v+56));off0=min(x[1] for x in A.values());start=Q_(raw_,v,base);shadow='hadow' in n;tot=0;joints=set();pad(L.vertices,8);p0=len(L.vertices);pos_=A['_p0'];stat[n]=[]
        for l,(off,cnt,first) in enumerate(LV):
            f=np.frombuffer(raw_,'<u2',cnt,off).reshape(-1,3).astype(int)+first;f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])];u,inv=np.unique(f,return_inverse=True);f=inv.reshape(-1,3)
            buf=np.lib.stride_tricks.as_strided(np.frombuffer(raw_,np.uint8,offset=start),(nv,stride),(stride,1))[u].copy() if len(u) else np.zeros((0,stride),np.uint8)
            fld=lambda k:A[k][1]-start
            if n in sheet and len(u):
                fu,_,_=A['_u0'];x=uread(fu,buf[:,fld('_u0'):]);x[:,1]*=.5;q=upack(fu,x);buf[:,fld('_u0'):fld('_u0')+q.shape[1]]=q
            B_=[buf];F_=[f];k0=len(buf)
            for p in g.parts:
                if (shadow and not (p.name in('trousers',) or getattr(p,'shade',False))) or ('hadow' in n and 'Parts' in n) or not (shadow or n==(getattr(p,'home',None) or g.shape)):continue
                q=p.L[min(3 if shadow else l,len(p.L)-1)]
                if not shadow and l>=len(p.L)+1 and len(p.L)<4:continue
                if l==4 and np.ptp(q['P'],axis=0).max()<.05:continue
                b=np.zeros((len(q['P']),stride),np.uint8)
                def put_(k,a):b[:,fld(k):fld(k)+a.shape[1]]=a
                put_('_p0',q['P'].astype('<f4').view('u1').reshape(len(b),-1));uv=q['uv']/S;uv=q['uv'] if getattr(p,'home',None) else np.c_[uv[:,0],uv[:,1]*.5] if p.old else np.c_[uv[:,0],.5+uv[:,1]*.5];put_('_u0',upack(A['_u0'][0],uv));T,s_=tangents(q['P'],q['N'],uv,q['F'])
                put_('_n0',pack(q['N'],np.ones(len(b))).view('u1').reshape(-1,4));put_('_t0',pack(T,np.where(s_<0,3,1)).view('u1').reshape(-1,4));c=np.array(q.get('c0',getattr(p,'c0',(128,77,0,255))),np.uint8);put_('_c0',np.broadcast_to(c if A['_c0'][0]==0x10b else np.zeros(4,np.uint8),(len(b),4)).copy())
                W=g.e._have(q['W'] or g.weights(q['P']));K=[k for k in W if W[k].max()>.004];M=np.stack([W[k] for k in K],1);o_=np.argsort(-M,1);w=np.take_along_axis(M,o_,1);w=np.maximum(w[:,:4]-w[:,4:5],0) if w.shape[1]>4 else w;o_=o_[:,:4];w=w[:,:4];ix=np.array([pix[k] for k in K])[o_]
                if w.shape[1]<4:w=np.pad(w,((0,0),(0,4-w.shape[1])));ix=np.pad(ix,((0,0),(0,4-ix.shape[1])))
                nw=W_[A['_w0'][0]][0];ni={0x30b:4,0x309:2}[A['_i0'][0]];w=np.where(w<.004,0,w);w[:,nw:]=0;w/=w.sum(1,keepdims=True);ix=np.where(w>0,ix,0);put_('_w0',wpack(A['_w0'][0],w));put_('_i0',ix[:,:ni].astype('u1'));joints|=set(int(x) for x in np.unique(ix[w>0]))
                B_.append(b);F_.append(q['F']+k0);k0+=len(b)
            buf=np.concatenate(B_);f=np.concatenate(F_)
            if not shadow and 'Body' not in n and 'Gradation' not in n and FINE and getattr(g,'fine',True):buf,f=refine(buf,f,A,start,pal,l,uread,upack,wpack,pack,rest=g.e.X,own=len(B_[0]))
            assert len(buf)<65535,(n,l,len(buf))
            if not len(f):buf=np.lib.stride_tricks.as_strided(np.frombuffer(raw_,np.uint8,offset=start),(nv,stride),(stride,1))[:1].copy();f=np.zeros((1,3),int)
            P=buf[:,fld('_p0'):fld('_p0')+12].copy().view('<f4') if pos_[0]==0x518 else None;mh=Q(d,o+24)+56*l
            if P is not None and len(F_)>1:
                bb=Q(d,o+56)+48*l;c0,e0=[np.array(struct.unpack_from('<3f',d,bb+12*i)) for i in(0,1)];lo,hi=np.minimum(P.min(0)-.03,c0-e0),np.maximum(P.max(0)+.03,c0+e0);c,e=(lo+hi)/2,(hi-lo)/2
                for a in range(2):struct.pack_into('<6f',d,bb+24*a,*c,*e)
                r=Q(d,o+64)+4*l;struct.pack_into('<f',d,r,max(struct.unpack_from('<f',d,r)[0],float(np.linalg.norm(e))))
            pad(L.indices);put(d,mh+32,len(L.indices));put(d,mh+44,f.size);put(d,mh+48,tot);put(d,Q(d,mh)+4,f.size);put(d,Q(d,mh+24),f.size*2);L.indices.extend(f.astype('<u2').tobytes());L.vertices.extend(buf.tobytes());tot+=len(buf);stat[n].append((len(buf),len(f)))
        spans.append((p0,tot,stride,fld('_i0'),{0x30b:4,0x309:2}.get(A['_i0'][0],1),0,0))
        if joints:
            a=Q(d,o+32);k=H16(d,o+88);had=set(struct.unpack_from('<%dH'%k,d,a));z=np.array(sorted(had|{L.names.index(pal[t]) for t in joints}),'<u2')
            if len(z)>k:at(d,o+32,L.add(z.tobytes()));short(d,o+88,len(z))
        put(d,v+72,p0);put(d,v+80,tot);put(d,Q(d,v+48),stride*tot)
    settle(L,g.e,spans)
    pad(L.indices,4096)
    for j in range(len(names)):v=Q(d,sh(d,j)+16);put(d,v+72,U32(d,v+72)+len(L.indices))
    if getattr(g,'bones',None):
        from falls import joints;joints(g,L)
    r=L.finish(fabric(g,raw_));os.makedirs(os.path.dirname(out),exist_ok=True);open(out,'wb').write(zstandard.ZstdCompressor(level=level).compress(r));return stat
I32=U32
class Whole(Layout):
    """Layout for files that an earlier step of the mod has added to: cape joints and their data behind the name list or behind the pictures. These blocks move in front of the names, their pointers with them"""
    def __init__(self,raw,name):
        r,s=B.bfres_check(raw);assert len(s)==5;x=raw.index(b'_STR');self.sections=s;pt=[B.rlt_ptrset([struct.unpack_from('<IHBB',raw,r+136+8*i) for i in range(h,h+c)]) for _,_,_,h,c in s]
        st={};p=x+20
        for _ in range(U32(raw,x+16)+1):v=B.sstr(raw,p);st[p]=v;p+=len(v)+3;p+=p%2
        far=[q for q in pt[0] if q>=x]+[Q(raw,q) for q in pt[0] if Q(raw,q)>=x and Q(raw,q) not in st];blk=[]
        if far:
            a=[t for t in far if t<s[0][2]];b=[t for t in far if t>=s[0][2]]
            if a:blk.append((min(a)&~7,s[0][2]))
            if b:lo=min(b)&~7;hi=min([t for _,t,_,_,_ in s[1:] if t>lo]+[r]);assert max(b)<hi and all(not t<=lo<t+n for _,t,n,_,_ in s[1:]);blk.append((lo,hi))
        self.d=bytearray(raw[:x]);mv_=[]
        for lo,hi in blk:pad(self.d,16);mv_.append((lo,hi,len(self.d)+lo%16-lo));self.d.extend(bytes(lo%16)+raw[lo:hi])
        new=lambda t:next((t+k for lo,hi,k in mv_ if lo<=t<hi),t);self.raw=raw;self.strings=dict(st);self.refs={};q0=set()
        for q in pt[0]:
            z=Q(raw,q);w=new(q);q0.add(w)
            if z in st:self.refs[w]=st[z]
            elif z>=x:at(self.d,w,new(z))
        pt[0]=q0;self.ptrs=pt;d=self.d;m=name.encode();self.dictionaries=[]
        for base in range(0,len(d)-24,8):
            if U32(d,base+8)!=0xffffffff or bytes(d[base:base+4]) not in(bytes(4),b'_DIC'):continue
            n=U32(d,base+4)
            if not 0<n<4096:continue
            k=[base+16+j*16 for j in range(1,n+1)]
            if all(q in self.refs for q in k) and any(m in self.refs[q] for q in k):self.dictionaries.append((base,[self.refs[q].decode() for q in k]))
        assert self.dictionaries;self.indices=bytearray();self.vertices=bytearray();self.names=list(BF.skl.skeleton(raw)[-1]);self.palette=slots_(raw)
def slots_(raw):return BF.armour.slots(raw)
def Q_(d,v,base):return base+U32(d,v+0x48)
