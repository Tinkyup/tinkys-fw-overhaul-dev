"""Build 1.2 playtest assets from the fitted battle pieces."""
from divine import read,path,emission,looks,work,decode,sha,struct,sys,np,B,mv,skl,zstandard,armour
from PIL import Image
import json, re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blendwork'/'battle12'))
from mars_sheath import hang
from braids import ud
from bfresw import Q,I,H
from armour import sh,put,pack_axis
names={'x04':'Mars','x06':'Credna','x07':'Kalla'}
folder=work/'battle12'
source=work/'battle-preview-uo4anpi2'/'Mods'
def bntx(d):
    _,p,n=B.bfres_bntx(d)
    return B.bntx_parse(d[p:p+n])
def archive(k):
    return read(source,path(k,'bfres'))
def atlas(k,cl):
    dst=folder/('CD_'+k)
    name=names[k]
    bx=bntx(archive(k))
    maps=[]
    for model in [cl,'0'+k[1:]]:
        maps.append({t.name[-2:]:t for t in bntx(archive(model))['texs'] if t.name.startswith(b'CD_')})
    for t in bx['texs']:
        if not t.name.startswith(b'CD_'):continue
        channel=t.name[-2:]
        if channel==b'CM':
            # The new fabrics already carry the character palette.
            for lv in range(t.mips):
                _,_,w,h,_=B.level_geom(t,lv)
                t.data=B.put_level_blocks(t.data,t,lv,np.broadcast_to(np.array([252,253]+[255]*6+[0]*6+[255,255],'u1'),(h,w,16)))
            continue
        layers=[]
        for j,stem in enumerate([name,name+'_Base']+(['CD_004'] if k=='x04' else [])):
            tx=maps[min(j,1)].get(channel)
            if tx:
                plane=B.astc_decode(B.level_blocks(tx,0),tx.fmt==0x3406).copy()
            else:
                assert channel==b'EM'
                plane=np.full((2048,2048,4),255,'u1')
            assert plane.shape==(2048,2048,4)
            # The back scrolls use a separate patch of Kalla's personal
            # sheet so their pale enamel does not recolor her belt.
            if k=='x07' and j==1 and channel in (b'NM',b'MU'):
                plane[1088:2032,1184:2016]=plane[:944,1216:2048].copy()
                from kalla_train import waist_sample
                y,x,v,u=waist_sample()
                plane[y,x]=plane[v.astype(int),u.astype(int)]
            if k=='x07' and j==0 and channel==b'MU':
                from kalla_design import trim_metal
                trim_metal(dst,plane)
            if channel in (b'BC',b'EM'):
                fn=dst/(stem+('_EM' if channel==b'EM' else '_BC' if j!=1 else '')+'.png')
                if fn.exists():
                    plane[:,:,:3]=np.asarray(Image.open(fn).convert('RGB'))
                else:
                    assert j and channel==b'EM'
                    plane[:,:,:3]=0
            if k=='x06' and j==0 and channel==b'BC':
                # CD_414a's six rivets share three islands between the sleeve
                # trim (ends at 1413) and glove details (start at 1473).
                original=B.astc_decode(B.level_blocks(tx,0),tx.fmt==0x3406)
                plane[1416:1472,1872:2040]=original[1416:1472,1872:2040]
            layers.append(plane)
        if k=='x04':
            top=np.hstack([layers[0],layers[2]])
            bottom=np.hstack([layers[1],layers[1]])
        else:top,bottom=layers
        im=Image.fromarray(np.vstack([top,bottom]))
        t.w,t.h=im.size
        t.mips=13
        t.brti.extend(bytes(8))
        t.rel=[]
        size=0
        for lv in range(t.mips):
            _,_,w,h,bh=B.level_geom(t,lv)
            t.rel.append(size)
            size+=((w+3)//4)*((h+8*bh-1)//(8*bh))*512*bh
        t.size=size
        t.data=bytes(size)
        struct.pack_into('<H',t.brti,0x16,t.mips)
        struct.pack_into('<II',t.brti,0x24,t.w,t.h)
        put(t.brti,0x50,size)
        for lv in range(t.mips):
            w,h,W,V,_=B.level_geom(t,lv)
            if lv:im=im.resize((w,h),Image.Resampling.BOX)
            arr=np.pad(np.asarray(im),((0,8*V-h),(0,8*W-w),(0,0)),mode='edge')
            blocks=B.astc_encode(arr,t.fmt==0x3406,quality='-fast')
            if k=='x06' and channel==b'BC' and lv==0:
                # Transfer the original BC blocks losslessly at full detail.
                blocks=blocks.copy()
                blocks[177:184,234:255]=B.level_blocks(maps[0][channel],0)[177:184,234:255]
            t.data=B.put_level_blocks(t.data,t,lv,blocks)
            assert np.array_equal(B.level_blocks(t,lv),blocks)
        print(k,t.name,im.size,t.size,flush=True)
    old=sys.modules.get('resdic')
    try:
        sys.modules['resdic']=mv.resdic
        raw=B.bntx_build(bx)
    finally:sys.modules['resdic']=old
    check=B.bntx_parse(raw)
    assert all(a.data==b.data and a.rel==b.rel and a.w==b.w and a.h==b.h for a,b in zip(check['texs'],bx['texs']))
    (dst/'fabric.bntx').write_bytes(raw)

def at(d,p,v):struct.pack_into('<Q',d,p,int(v))
def short(d,p,v):struct.pack_into('<H',d,p,int(v))
def pad(d,n=8):d.extend(bytes(-len(d)%n))
class Layout:
    """Append the additional skin lists before the FRES string pool and recalculate relocations."""
    def __init__(self,raw,old,new):
        self.raw=raw
        r,s=B.bfres_check(raw)
        assert len(s)==5
        self.sections=s
        self.ptrs=[]
        for _,start,size,head,count in s:
            entries=[struct.unpack_from('<IHBB',raw,r+136+8*i) for i in range(head,head+count)]
            self.ptrs.append(B.rlt_ptrset(entries))
        x=raw.index(b'_STR')
        self.d=bytearray(raw[:x])
        self.strings={}
        self.refs={}
        p=x+20
        for _ in range(I(raw,x+16)+1):
            val=B.sstr(raw,p)
            self.strings[p]=val.replace(old,new)
            p+=len(val)+3
            p+=p%2
        assert p==s[0][2]
        for q in self.ptrs[0]:
            end=Q(raw,q)
            if end>=x:
                self.refs[q]=self.strings[end]
        # Identify only the affected ResDic tables, including model and shape keys.
        self.dictionaries=[]
        for base in range(0,x-24,8):
            if I(raw,base+8)!=0xffffffff or raw[base:base+4] not in [bytes(4),b'_DIC']:continue
            n=I(raw,base+4)
            if not 0<n<4096:continue
            pointers=[base+16+j*16 for j in range(1,n+1)]
            if all(q in self.refs for q in pointers) and any(old in B.sstr(raw,Q(raw,q)) for q in pointers):
                self.dictionaries.append((base,[self.refs[q].decode() for q in pointers]))
        assert len(self.dictionaries)>=3
        self.indices=bytearray()
        self.vertices=bytearray()
        self.names=[s.replace(old.decode(),new.decode()) for s in skl.skeleton(raw)[-1]]
        self.palette=armour.slots(raw)
    def add(self,blob):
        pad(self.d)
        p=len(self.d)
        self.d.extend(blob)
        return p
    def dictionary(self,keys):
        p=self.add(bytes(8+16*(1+len(keys))))
        put(self.d,p+4,len(keys))
        for i,key in enumerate(['']+keys):
            q=p+16+16*i
            self.refs[q]=key.encode()
            self.ptrs[0].add(q)
        self.dictionaries.append((p,keys))
        return p
    def skirt(self,other):
        # Keep the complete personal mantle. Add the Blade's descendant chains to
        # the shared skirt pivots together with their physics data and inverse binds.
        raw=self.raw
        d=self.d
        offset,old,stride,count,names=skl.skeleton(raw)
        names=self.names
        donor=skl.bones(other)[0]
        keep=[b for b in donor if '__Sk_' in b['name']]
        bones=self.add(raw[old:old+stride*count]+bytes(stride*len(keep)))
        assert stride==96 and H(raw,offset+60)==0
        at(d,offset+16,bones)
        for j in range(count):
            for field in [0,8,16]:
                q=bones+j*stride+field
                self.ptrs[0].add(q)
                if not field:self.refs[q]=names[j].encode()
        self.names=names+[b['name'] for b in keep]
        slots=list(self.palette)
        def inverse(src,k):
            srcfs=src.index(b'FSKL')
            p=Q(src,srcfs+32)+48*k
            return src[p:p+48]
        inverses=[inverse(raw,k) for k in range(len(slots))]
        # Class skirt roots share the same body parent and joint basis.
        for b in donor:
            name=b['name']
            if not name.startswith('Jnt_C_Skirt'):continue
            j=names.index(name)
            q=bones+j*stride
            z=b['off']
            assert names[H(d,q+42)]==donor[b['parent']]['name']
            assert H(d,q+50)==H(other,z+50)==0
            d[q+52:q+stride]=other[z+52:z+stride]
            inverses[slots.index(name)]=inverse(other,H(other,z+44))
        # The original scabbard chains now hang from the Blade's C0 pivot.
        # Recompute only their inverse binds relative to that pivot. Character
        # motion, the mantle and the class skirt retain their own transforms.
        from scipy.spatial.transform import Rotation
        def bind(name):
            if name=='Jnt_C_SkirtC0':
                rows=np.frombuffer(inverses[slots.index(name)],'<f4').reshape(3,4)
                return np.linalg.inv(np.vstack([rows,[0,0,0,1]]))
            b=personal[names.index(name)]
            assert '__Sr_' in name or '__Sw_' in name
            local=np.eye(4)
            local[:3,:3]=Rotation.from_euler('xyz',b['r'][:3]).as_matrix()@np.diag(b['s'])
            local[:3,3]=b['t']
            return bind(names[b['parent']])@local
        personal=skl.bones(raw)[0]
        for name in slots:
            if '__Sr_' in name or '__Sw_' in name:
                inverses[slots.index(name)]=np.linalg.inv(bind(name))[:3].astype('<f4').tobytes()
        for j,b in enumerate(keep,count):
            q=bones+stride*j
            p=b['off']
            d[q:q+stride]=other[p:p+stride]
            self.refs[q]=b['name'].encode()
            self.ptrs[0].update((q,q+8,q+16))
            parent=self.names.index(donor[b['parent']]['name'])
            assert parent<j
            short(d,q+40,j)
            short(d,q+42,parent)
            if H(other,p+44)!=65535:
                short(d,q+44,len(slots))
                slots.append(b['name'])
                inverses.append(inverse(other,H(other,p+44)))
            props=ud.userdata(other,p)
            if not props:continue
            table=self.add(bytes(64*len(props)))
            at(d,q+8,table)
            at(d,q+16,self.dictionary([v[0] for v in props]))
            for i,(key,ty,vals,pos) in enumerate(props):
                assert ty in (0,1)
                dest=table+64*i
                src=Q(other,p+8)+64*i
                d[dest:dest+64]=other[src:src+64]
                self.refs[dest]=key.encode()
                at(d,dest+8,self.add(other[pos:pos+4*len(vals)]))
                self.ptrs[0].update((dest,dest+8))
        at(d,offset+8,self.dictionary(self.names))
        at(d,offset+24,self.add(np.array([self.names.index(s) for s in slots],'<u2').tobytes()))
        at(d,offset+32,self.add(b''.join(inverses)))
        short(d,offset+56,len(self.names))
        short(d,offset+58,len(slots))
        self.palette=slots
        assert len(slots)==111 and len(self.names)==167
    def finish(self,texture):
        d=self.d
        for off,keys in self.dictionaries:
            for j,row in enumerate(mv.resdic.build(keys)):
                struct.pack_into('<IHH',d,off+8+16*j,*row)
        pad(d)
        st=len(d)
        short(d,22,st%65536)
        strings=list(dict.fromkeys([*self.strings.values(),*self.refs.values()]))
        assert strings[0]==b''
        d.extend(b'_STR'+bytes(12)+struct.pack('<I',len(strings)-1))
        pos={}
        for name in strings:
            pos[name]=len(d)
            d.extend(struct.pack('<H',len(name))+name+b'\0')
            pad(d,2)
        for q,key in self.refs.items():at(d,q,pos[key])
        assert Q(d,208)==st+20
        put(d,16,Q(d,32)+2)
        put(d,216,len(d)-st)
        meta=len(d)
        pad(d,4096)
        pad(self.indices,4096)
        pad(self.vertices,4096)
        old=self.sections
        new=[[0,0,meta,0,0]]
        for j,block in enumerate([self.indices,self.vertices,self.raw[old[3][1]:old[3][1]+old[3][2]],texture],1):
            pad(d,4096)
            start=len(d)
            d.extend(block)
            if j==4:pad(d,4096)
            new.append([0,start,len(d)-start,0,0])
            for q in self.ptrs[j]:
                if Q(d,q):at(d,q,Q(d,q)-old[j][1]+start)
        put(d,Q(d,176)+4,new[3][1]-new[1][1])
        at(d,Q(d,184)+8,len(texture))
        entries=[]
        for j,points in enumerate(self.ptrs):
            rec=B.rlt_entries(points)
            assert B.rlt_ptrset(rec)==points
            new[j][3:]=len(entries),len(rec)
            entries.extend(rec)
            for q in points:
                dest=Q(d,q)
                assert not dest or new[j][1]<=dest<new[j][1]+new[j][2],(j,q,dest,new[j])
        r=len(d)
        at(d,st+8,r-st)
        d.extend(b'_RLT'+struct.pack('<3I',r,5,0))
        for section in new:d.extend(struct.pack('<QIIII',*section))
        for rec in entries:d.extend(struct.pack('<IHBB',*rec))
        put(d,24,r)
        put(d,28,len(d))
        assert B.bfres_check(d)==(r,new)
        assert B.bfres_bntx(d)[2]==len(texture)
        assert armour.slots(d)==self.palette
        assert [b['name'] for b in skl.bones(d)[0]]==self.names
        for p,keys in self.dictionaries:assert [r[3] for r in mv.resdic.read(d,p)[1:]]==keys
        return bytes(d)

# Each list groups Blender pieces into one compatible native draw call.
groups={'x04':{0:[0,2],1:[1,3,4]},'x07':{0:[0,3],1:[1,2,4,5,6]},'x06':{0:[0],1:[1],2:[2,4],3:[3]}}
def combine(k,layout,root):
    d=layout.d
    parts=json.loads((root/'parts.json').read_text())
    sources={s['source']:B.bfres_shapes(archive(s['source'])) for s in parts}
    selected=groups[k]
    # CD_004_PartsA is a separately drawn, fully rigged holster. Preserve
    # the original five distance meshes and dedicated shadow, without also
    # baking a duplicate into the coat or main shadow.
    if k=='x04':
        assert len(parts)==6 and parts[5]['source']=='004' and parts[5]['shape']==3
    if k=='x07':
        assert parts[5]['object']=='Kalla • Leaf garlands'
        assert parts[5]['source']=='007' and parts[5]['shape']==1
        assert parts[6]['object']=='Kalla • Apsaras hip jewels' and parts[6]['source']=='419a'
    main_count=len(parts)-(k=='x04')
    assert sorted(sum(selected.values(),[]))==list(range(main_count))
    def encode(j,lod,stride,count,attrs,shadow):
        info=parts[j]
        src=info['source']
        _,p0,uv0,_,attr0=sources[src][info['shape']]
        with np.load(root/f'{j}.{lod}.npz',allow_pickle=False) as a:
            p,n,t,sign,u,f,i,w,vid=[a[s] for s in 'p n t sign uv f i w src'.split()]
        assert np.isfinite(p).all() and np.isfinite(u).all()
        assert vid.min()>=0 and vid.max()<len(p0)
        assert w[:,count:].max(initial=0)<1e-6 or shadow
        w=w[:,:count].copy()
        w/=w.sum(1)[:,None]
        mapping=np.array([layout.palette.index(name) if name in layout.palette else -1 for name in info['groups']])
        idx=mapping[i[:,:count]]
        idx[w==0]=0
        assert idx.min()>=0 and idx.max()<256
        if 'base' not in info['material']:
            if k=='x04':u[:,0]=(u[:,0]+(j==4))*.5
            u[:,1]=(u[:,1]+(src.startswith('0') and not (k=='x04' and j==4)))*.5
        buf=np.zeros((len(p),stride),dtype='u1')
        def store(field,data):
            start=stride-attrs[field][1].shape[1]
            a=np.ascontiguousarray(data).view('u1').reshape(len(p),-1)
            buf[:,start:start+a.shape[1]]=a
        store('_w0',w.astype('<f4'))
        store('_p0',p.astype('<f4'))
        store('_i0',idx.astype('u1'))
        store('_u0',u.astype('<f2'))
        store('_c0',attr0['_c0'][1][vid,:4])
        # Maintain smooth splits and handedness on unchanged source geometry.
        use=(np.linalg.norm(p-p0[vid],axis=1)<1e-6)&(lod==0)
        for key,v,s in [('_n0',n,np.ones(len(p))),('_t0',t,np.where(sign<0,3,1))]:
            raw=pack_axis(v.clip(-1,1),s)
            near=np.linalg.norm(v,axis=1)<.5
            raw[use|near]=attr0[key][1][vid[use|near],:4]
            store(key,raw)
        return buf,f,p,set(idx[w>0])
    shapes=B.bfres_shapes(layout.raw)
    for j,(name,_,_,_,attrs) in enumerate(shapes):
        o=sh(d,j)
        v=Q(d,o+16)
        stride=I(d,Q(d,v+56))
        count,levels=d[o+90:o+92]
        shadow=name.startswith('ShadowModel') and 'Parts' not in name
        assert d[v+77]==1 and levels==(1 if name.startswith('Shadow') else 5)
        joints=set()
        count_v=0
        pad(layout.vertices,8)
        start=len(layout.vertices)
        for l in range(levels):
            m=Q(d,o+24)+56*l
            assert H(d,m+52)==1 and I(d,m+40)==1 and I(d,m+36)==3
            if j in selected or shadow:
                blocks=[]
                polys=[]
                verts=[]
                ix=0
                for part in (range(main_count) if shadow else selected[j]):
                    b,f,p,js=encode(part,4 if shadow else l,stride,count,attrs,shadow)
                    blocks.append(b)
                    polys.append(f+ix)
                    verts.append(p)
                    ix+=len(b)
                    joints.update(js)
                buf=np.vstack(blocks)
                tri=np.vstack(polys)
                xyz=np.vstack(verts)
                assert 0<=tri.min() and tri.max()<len(buf)<65536
                # Use conservative local bounds to cover the independently fitted panels.
                center=(xyz.max(0)+xyz.min(0))/2
                extent=(xyz.max(0)-xyz.min(0))/2+.03
                for a in range(2):
                    struct.pack_into('<6f',d,Q(d,o+56)+48*l+24*a,*center,*extent)
                struct.pack_into('<f',d,Q(d,o+64)+4*l,max(1.4,np.linalg.norm(extent)))
            elif k=='x04' and j in (3,5):
                raw=layout.raw
                assert 'PartsA' in name
                assert layout.palette[:len(armour.slots(raw))]==armour.slots(raw)
                # The holster shares the personal coat quadrant of the atlas.
                count_idx=I(raw,m+44)
                tri=np.frombuffer(raw,'<u2',count_idx,armour.pool(raw)+I(raw,m+32)).reshape(-1,3)
                first=I(raw,m+48)
                last=I(raw,m+56+48) if l+1<levels else I(raw,v+80)
                assert first==count_v and tri.max()<last-first
                base=armour.pool(raw)+I(raw,v+72)+first*stride
                buf=np.frombuffer(raw,'u1',(last-first)*stride,base).reshape(-1,stride).copy()
                col=stride-attrs['_p0'][1].shape[1]
                pos=buf[:,col:col+12].view('<f4')
                pos[:]=hang(pos,tri,j==5)
                if j==3:
                    col=stride-attrs['_u0'][1].shape[1]
                    uv=buf[:,col:col+4].view('<f2')
                    uv[:]=(uv.astype(float)+[1,0])*.5
            else:
                # Optional parts absent in the source have one zero-area primitive.
                raw=layout.raw
                base=armour.pool(raw)+I(raw,v+72)
                buf=np.frombuffer(raw,'u1',stride,base).reshape(1,stride)
                tri=np.zeros((1,3),dtype='i4')
            pad(layout.indices)
            put(d,m+32,len(layout.indices))
            put(d,m+44,tri.size)
            put(d,m+48,count_v)
            put(d,Q(d,m)+4,tri.size)
            put(d,Q(d,m+24),tri.size*2)
            layout.indices.extend(tri.astype('<u2').tobytes())
            layout.vertices.extend(buf.tobytes())
            count_v+=len(buf)
        if joints:
            arr=np.array(sorted(layout.names.index(layout.palette[t]) for t in joints),'<u2')
            at(d,o+32,layout.add(arr.tobytes()))
            short(d,o+88,len(arr))
        assert len(layout.vertices)-start==stride*count_v
        put(d,v+72,start)
        put(d,v+80,count_v)
        put(d,Q(d,v+48),stride*count_v)
    pad(layout.indices,4096)
    for j in range(len(shapes)):
        v=Q(d,sh(d,j)+16)
        put(d,v+72,I(d,v+72)+len(layout.indices))

def pack(k,cl):
    dest=folder/('CD_'+k)
    model='004' if k=='x04' else cl
    a=Layout(archive(model),('CD_'+model).encode(),('CD_'+k).encode())
    if k=='x04':a.skirt(archive(cl))
    combine(k,a,dest)
    raw=a.finish((dest/'fabric.bntx').read_bytes())
    m=read(source,path(k,'matb'))
    mat=B.matb_parse(m[:-56])
    if k!='x04':
        # Class template has two material slots. Retain the calibrated skin and emissive dress.
        assert [B._cs(t['name']) for t in mat['mats']]==[b'Mat_Body',b'Mat_Dress',b'Mat_Gradation']
        mat['mats']=mat['mats'][:2]
    params={p:v for p,v,_ in mat['mats'][1]['params']}
    # Aurora, Jurah and Smyrnos all use 5.5 on the dress. Keep weapon RGB.
    params[b'EmissionIntensity'][:]=[5.5]
    m=B.matb_build(mat)+(m[-56:] if k=='x04' else b'')
    for ext,data in [('bfres',raw),('matb',m)]:
        f=folder/f'CD_{k}.{ext}.zst'
        payload=zstandard.ZstdCompressor(level=6).compress(data)
        f.write_bytes(payload)
        assert decode(f.read_bytes())==data
        print(f.name,len(payload),sha(payload),flush=True)

def restore_mars_sheath(data):
    # Older fitted-model inputs still suppress PartsA on Mars's battle row.
    # Never change the stock outfit, cutscenes, or the effect registration.
    from battle import IsFile,values,edit,offsets,body
    table=IsFile(data)
    rows=values(table,0)
    condition=str([['AID_マーズ','FWALT','!デモ','!劇場']])
    [i]=[i for i,(_,r) in enumerate(rows) if r[0]==condition]
    name=body('x04')
    assert name=='CD_x04'
    old=rows[i][1][1]
    if old==name:
        return data
    assert old=='CD_x04(-A)',old
    edit(table,0,[offsets(table,0)[i]]).sptr(0,1,name)
    result=table.encode()
    dest=IsFile(result)
    label,row=rows[i]
    rows[i]=(label,(row[0],name,*row[2:]))
    assert values(dest,0)==rows
    assert values(dest,1)==values(IsFile(data),1)
    return result

def bindings():
    from battle import IsFile,values,edit,offsets
    rel='romfs/GameData/AssetTable.bin'
    data=(source/rel).read_bytes()
    old=b'Model_Legend_RadialB (Jnt_R_ClothCD1__Cr_02)'
    new=old.replace(b'__Cr_',b'__Hr_')
    assert data.count(old)==1 and len(old)==len(new)
    fixed=data.replace(old,new)
    before=values(IsFile(data),1)
    after=values(IsFile(fixed),1)
    assert [n for (n,v),(k,w) in zip(before,after,strict=True) if (n,v)!=(k,w)]==['CD_x06']
    # Mask the bow's attached prop only on Kalla's gameplay battle row.
    table=IsFile(fixed)
    v=values(table,0)
    [j]=[a for a,(_,r) in enumerate(v) if r[1]=='CD_x07']
    assert 'FWALT' in v[j][1][0] and v[j][1][13]=='[]'
    edit(table,0,[offsets(table,0)[j]]).strs(0,13,['null(Loc_C_Quiver)'])
    fixed=table.encode()
    vv=values(IsFile(fixed),0)
    assert [i for i,(a,b) in enumerate(zip(v,vv,strict=True)) if a!=b]==[j]
    assert 'null(Loc_C_Quiver)' in vv[j][1][13]
    assert [i for i,(a,b) in enumerate(zip(v[j][1],vv[j][1],strict=True)) if a!=b]==[13]
    assert values(IsFile(fixed),1)==after
    from credna_idle import assets
    table = IsFile(assets(restore_mars_sheath(fixed)))
    [j] = [i for i, (_, row) in enumerate(values(table, 0)) if row[1] == 'CD_x07']
    edit(table, 0, [offsets(table, 0)[j]]).sptr(0, 4, 'HR_x07')
    from rider_outfits import route
    return rel,route(table.encode()),dict(after)

def check_mask(k,d):
    # Compare lit pixels actually sampled by surviving class UVs, excluding
    # removed geometry and unused areas of the texture sheet.
    from audit_accents import coverage
    def intensity(model):
        t=next(t for t in bntx(model)['texs'] if t.name.endswith(b'_EM'))
        return B.astc_decode(B.level_blocks(t,0),False)[:,:,:3].max(2)
    glow=intensity(d)
    used=coverage(d,glow.shape[1],glow.shape[0],'Mat_Dress')
    donor=archive(next(cl for key,cl,*_ in looks if key==k))
    class_glow=intensity(donor)
    keep=used[:2048,:2048] & (class_glow>20)
    ratio=(glow[:2048,:2048][keep]>20).mean()
    p90=np.percentile(glow[used & (glow>20)],90)
    # Reference dress p90 values after ASTC are 194, 193 and 188.
    assert keep.sum()>9000 and ratio>.98 and 185<=p90<=198,(k,ratio,p90)
    if k=='x07':
        # Overall coverage cannot detect an entire removed ornament. Check
        # each of the five class inlays per hip on the exported face centers.
        with np.load(folder/'CD_x07/6.0.npz') as hips:
            src=hips['src'][hips['f'][:1044]]
            _,p,u,_,_=B.bfres_shapes(donor)[1]
            assert np.allclose(hips['uv'][hips['f'][:1044]],u[src])
            x,y=(u[src].mean(1)*2048).astype(int).T
            pos=p[src].mean(1)
            angles=np.degrees(np.arctan2(pos[:,0],pos[:,2]))
            zone=np.digitize(abs(angles),[60,79,107,124])
            # The mask can cover every triangle even if the actual jewels
            # have shrunk. Compare each lit patch in 3D on the same faces.
            def panel_area(tri):
                a,b,c=tri.transpose(1,0,2)
                return .5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
            original=panel_area(p[src])
            fitted=panel_area(hips['p'][hips['f'][:1044]])
            sizes=[]
            for side in (-1,1):
                for j in range(5):
                    select=(angles*side>0)&(zone==j)&(class_glow[y,x]>20)
                    assert select.sum()>=7 and (glow[y[select],x[select]]>20).all(),(side,j)
                    size=fitted[select].sum()/original[select].sum()
                    assert .95<=size<=1.05,(side,j,size)
                    sizes.append(size)
        print('Kalla: 10 class hip inlays verified, area percentages',np.round(np.array(sizes)*100,1))
    if k=='x04':
        # The Blade sandal straps have no class emission. Its platform
        # carries three lit bars on a different part of the sheet.
        for x,y,w,h in [(44,1219,100,34),(158,1217,92,31),(208,1316,98,35),(208,1351,54,6)]:
            assert class_glow[y:y+h,x:x+w].max()<16 and glow[y:y+h,x:x+w].max()<16
        for x in (968,991,1013):
            assert glow[3:12,x:x+11].max()>100
        # Eight sun rays and center, with no emission in the outer rim.
        sun=glow[2048:,:2048]
        assert sun[1403,947]>128
        for a in np.arange(8)*np.pi/4:
            x,y=np.cos(a),np.sin(a)
            for radius in (55,72,91):
                assert sun[round(1403+y*radius),round(947+x*radius)]>65
            assert sun[round(1403+y*130),round(947+x*130)]<16
    if k=='x06':
        # Check the engraved lines across the white breastplate, including
        # the sections where the previous mask dropped to zero.
        from scipy.ndimage import label
        mask=next(t for t in bntx(donor)['texs'] if t.name.endswith(b'_CM'))
        channels,_=label(B.astc_decode(B.level_blocks(mask,0),False)[1700:2048,:360,0]>127)
        piping=channels==channels[164,176]
        values=glow[1700:2048,:360][piping]
        assert len(values)==12095 and values.min()>110 and np.percentile(values,1)>163
        def rivets(model):
            t=next(t for t in bntx(model)['texs'] if t.name.endswith(b'_BC'))
            return B.level_blocks(t,0)[177:184,234:255]
        assert np.array_equal(rivets(d),rivets(donor))
        assert glow[1418:1470,1874:2038].max()<20
    print(k,'retained class emission coverage',round(100*ratio,2),'percent, p90',p90,flush=True)

def check(k,rows):
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blendwork'))
    # The survey helper substitutes a positions-only reader at import time.
    parse=B.bfres_shapes
    import survey as s
    B.bfres_shapes=parse
    root=folder/f'CD_{k}'
    b=s.Body('CD_'+k,str(root.with_suffix('.bfres.zst')))
    d=b.d
    assert not b.skip
    anchors=re.findall(r'\((Jnt_[^)]+)\)',rows['CD_'+k][4])
    assert len(anchors)==2 and all(n in b.W0 for n in anchors),anchors
    mats=decode(root.with_suffix('.matb.zst').read_bytes())
    if k=='x04':
        assert mats[-56:]==read(source,path(k,'matb'))[-56:]
        mats=mats[:-56]
    mat=B.matb_parse(mats)
    assert B.matb_build(mat)==mats
    params={p:v for p,v,_ in mat['mats'][1]['params']}
    weapon_id=next(w for key,_,_,w,_ in looks if k==key)
    assert params[b'EmissionIntensity']==[5.5] and params[b'EmissionColor']==emission(source,weapon_id)
    mn=[B._cs(m['name']).decode() for m in mat['mats']]
    assert all(f'CD_{k}_{c}'.encode() in [t.name for t in bntx(d)['texs']] for c in ('BC','NM','EM','CM','MU'))
    check_mask(k,d)
    parts=json.loads((root/'parts.json').read_text())
    palette=np.array([b.NM[t] for t in b.mtb])
    shapes=B.bfres_shapes(d)
    total=0
    for j,selected in groups[k].items():
        name,p,u,tri,a=shapes[j]
        assert name.split('__')[-1] in mn
        o=sh(d,j)
        N=d[o+90]
        assert d[o+91]==5
        w=a['_w0'][1][:,:N*4].copy().view('<f4')
        i=a['_i0'][1][:,:N]
        assert i.max()<len(palette) and np.allclose(w.sum(1),1)
        pos=0
        for lod in range(5):
            m=Q(d,o+24)+56*lod
            first=I(d,m+48)
            assert first==pos
            ff=np.frombuffer(d,'<u2',I(d,m+44),armour.pool(d)+I(d,m+32)).reshape(-1,3)
            if lod==0:assert np.array_equal(ff,tri)
            face=0
            for part in selected:
                with np.load(root/f'{part}.{lod}.npz',allow_pickle=False) as x:
                    n=len(x['p'])
                    r=slice(pos,pos+n)
                    assert np.array_equal(p[r],x['p'])
                    assert np.array_equal(ff[face:face+len(x['f'])],x['f']+(pos-first))
                    assert np.allclose(w[r],x['w'][:,:N],atol=1e-6)
                    nz=w[r]>0
                    expected=np.array(parts[part]['groups'])[x['i'][:,:N][nz]]
                    assert np.array_equal(palette[i[r][nz]],expected)
                    uv=x['uv']
                    if 'base' not in parts[part]['material']:
                        if k=='x04':uv[:,0]=(uv[:,0]+(part==4))/2
                        uv[:,1]=(uv[:,1]+(part==3 if k=='x04' else part==4 or (k=='x07' and part==5)))/2
                    assert np.array_equal(u[r],uv.astype('<f2'))
                    face+=len(x['f'])
                    pos+=n
            assert face==len(ff)
            if lod==0:total+=face
        assert pos==len(p)
    if k=='x04':
        assert shapes[3][0]=='CD_x04_PartsA__Mat_Dress'
        assert shapes[5][0]=='ShadowModel_PartsA__Mat_Dress'
        stock=archive('004')
        original=B.bfres_shapes(stock)
        for j in (3,5):
            _,p,u,tri,attrs=shapes[j]
            _,p0,u0,t0,a0=original[j]
            assert np.array_equal(tri,t0)
            assert np.array_equal(u,((u0+[1,0])*.5).astype('<f2') if j==3 else u0)
            for l in range(d[sh(d,j)+91]):
                def indices(raw):
                    m=Q(raw,sh(raw,j)+24)+56*l
                    return np.frombuffer(raw,'<u2',I(raw,m+44),armour.pool(raw)+I(raw,m+32))
                assert np.array_equal(indices(d),indices(stock))
                m=Q(d,sh(d,j)+24)+56*l
                start=I(d,m+48)
                end=I(d,m+56+48) if l+1<d[sh(d,j)+91] else len(p)
                target=hang(p0[start:end],indices(stock).reshape(-1,3),j==5)
                assert np.array_equal(p[start:end],target)
        with np.load(root/'5.0.npz',allow_pickle=False) as x:
            assert np.array_equal(x['p'],shapes[3][1][x['src']])
            assert np.array_equal(x['src'][x['f']],original[3][3])
        total+=len(shapes[3][3])
    assert total=={'x04':35323,'x07':45707,'x06':29432}[k]
    family,weapon={'x04':('420MA','W1'),'x06':('414MA','W3'),'x07':('418FA','W4')}[k]
    count=0
    for clip in ['IdleLoop','IdleStart','AttackC' if k!='x07' else 'AttackS1']:
        c,A,_=s.clipf([family if clip!='AttackS1' else '998FA'],weapon,clip)
        for frame in np.linspace(0,A.frames-1,6,dtype=int):
            W=b.pose(c,A,int(frame))
            W=s.gsettle(b,W,s.gcols(b,W),[],pat='.')[0]
            P=np.vstack(b.skin(W))
            assert np.isfinite(P).all() and np.ptp(P,axis=0).max()<6,(k,clip,frame)
            count+=1
    print(k,total,'triangles, 5 levels,',count,'pose samples, effects',anchors,flush=True)

def stage(rel,data):
    import csv,shutil,tempfile
    from common import game,build
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    latest=work/'latest.txt'
    old=work/latest.read_text().strip()
    assert old.resolve().parent==work.resolve()
    payload={'Mods/'+rel:data}
    for k in names:
        for ext in ('bfres','matb'):
            name=f'CD_{k}.{ext}.zst'
            raw=(folder/name).read_bytes()
            if ext=='bfres' and k in ('x04','x06'):
                from clearance import expected
                body=decode(raw)
                fitted=expected(old/'Mods',k,body)
                if fitted!=body:raw=zstandard.ZstdCompressor(level=8).compress(fitted)
            # Preserve compressed bytes where the material was unchanged.
            prev=(source/path(k,ext)).read_bytes()
            payload['Mods/'+path(k,ext)]=prev if decode(prev)==decode(raw) else raw
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))
    seen=set()
    for r in rows[1:]:
        name='/'.join(r[:2])
        if name not in payload:continue
        assert name not in seen
        seen.add(name)
        prev=(old/name).read_bytes()
        assert sha(decode(prev))==r[-1] and (oc/'mods'/name).read_bytes()==prev,name
        r[-1]=sha(decode(payload[name]))
    assert seen==payload.keys()
    if all((old/name).read_bytes()==raw for name,raw in payload.items()):
        print('Already staged',old)
        return
    if '--mars-sheath' in sys.argv and '--kalla' in sys.argv:
        # Rebase the pending visibility fix and the outfit on the live stage.
        changed={n for n,v in payload.items() if (old/n).read_bytes()!=v}
        assert changed=={'Mods/'+rel,'Mods/'+path('x07','bfres')}
        assert restore_mars_sheath((old/'Mods'/rel).read_bytes())==data
    elif '--credna' in sys.argv:
        # Credna's robe only (hood D, 2026-12-22): her model archive alone changes.
        assert {n for n,v in payload.items() if (old/n).read_bytes()!=v}=={'Mods/'+path('x06','bfres')}
    elif '--kalla' in sys.argv:
        # Kalla's mesh and baked fabric share a single model archive.
        assert {n for n,v in payload.items() if (old/n).read_bytes()!=v}=={'Mods/'+path('x07','bfres')}
    elif '--mars-sheath' in sys.argv:
        # The fitted holster already exists in the model. Change only the
        # main table after checking the delta against the installed copy.
        assert {n for n,v in payload.items() if (old/n).read_bytes()!=v}=={'Mods/'+rel}
        assert restore_mars_sheath((old/'Mods'/rel).read_bytes())==data
    elif old!=source.parent:
        assert old.name=='battle12-preview-shktmiel'
        assert {n for n,v in payload.items() if (old/n).read_bytes()!=v}==set(payload)
    new=Path(tempfile.mkdtemp(prefix='battle12-preview-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):
        shutil.copy2(work/name,new/('before-'+name))
    shutil.copytree(oc/'save',new/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):
        shutil.copytree(old/name,new/name)
    for name,raw in payload.items():
        (new/name).write_bytes(raw)
        assert (new/name).read_bytes()==raw
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(new.name+'\n')
    print('Previous stage',old.name,flush=True)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable validation assertions')
    rel,data,rows=bindings()
    for k,cl,*_ in looks:
        if '--kalla' in sys.argv and k!='x07':continue
        if '--credna' in sys.argv and k!='x06':continue
        if '--atlas' in sys.argv:atlas(k,cl)
        if '--check' not in sys.argv:pack(k,cl)
    for k in names:check(k,rows)
    if '--stage' in sys.argv:stage(rel,data)
