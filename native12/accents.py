"""Extend the handle's red mask over fixed paint on gameplay weapons and shields."""
from common import *
import bfresw as B
from braids import mv
import numpy as np,copy,json
from audit_accents import coverage
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from scipy.ndimage import binary_dilation,label

cache=work/'accent-build'
def pixels(t):
    assert t.fmt in (0x3401,0x3406)
    return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[:t.h,:t.w].copy()

def encode(t,image,paint=None):
    # Recompress only changed blocks. Group them into a temporary ASTC atlas.
    buf=t.data
    img=Image.fromarray(image)
    if paint is not None:im=Image.fromarray(paint.astype('u1')*255)
    for lv in range(t.mips):
        w,h,W,H,_=B.level_geom(t,lv)
        def pad(arr):
            return np.pad(arr,((0,H*8-h),(0,W*8-w),(0,0)),mode='edge').reshape(H,8,W,8,-1).transpose(0,2,1,3,4)
        x=pad(np.asarray(img.resize((w,h),Image.Resampling.BOX)))
        if paint is None:
            blocks=B.astc_encode(x.transpose(0,2,1,3,4).reshape(H*8,W*8,4),t.fmt==0x3406,'-fast')
        else:
            hit=pad(np.array(im.resize((w,h),Image.Resampling.BOX))[:,:,None]).any((2,3,4))
            n=int(hit.sum())
            if not n:continue
            stride=min(n,128)
            part=np.pad(x[hit],((0,-n%stride),(0,0),(0,0),(0,0)),mode='edge')
            chunk=part.reshape(-1,stride,8,8,4).transpose(0,2,1,3,4).reshape(-1,stride*8,4)
            blocks=B.level_blocks(t,lv).copy()
            blocks[hit]=B.astc_encode(chunk,t.fmt==0x3406,'-fast').reshape(-1,16)[:n]
        buf=B.put_level_blocks(buf,t,lv,blocks)
    t.data=buf

def mask(bc,cm,em,use):
    r,g,b=bc[:,:,:3].astype('i2').transpose(2,0,1)
    hi=np.maximum.reduce([r,g,b])
    chroma=hi-np.minimum.reduce([r,g,b])
    # Warm metallic gold and leather occupy the middle of the red-yellow arc.
    hue=(b>r+10)|(g>r+8)|((r>g+16)&(100*(g-b)<30*(r-b)))|((b>g+13)&(r>=b))
    eligible=(cm[:,:,:3].max(2)<32)&(em<32)&(bc[:,:,3]>8)
    seed=eligible&hue&(hi>=72)&(chroma>=38)&use
    groups,n=label(seed,np.ones((3,3)))
    keep=seed&(np.bincount(groups.ravel())[groups]>=12)
    if keep.sum()<24:return keep&False
    return binary_dilation(keep,iterations=2)&eligible&(hue|(chroma<38))&(chroma>=19)

def build(data,raw):
    mb=B.matb_parse(raw)
    _,o,n=B.bfres_bntx(data)
    bx=B.bntx_parse(data[o:o+n])
    T={t.name:t for t in bx['texs']}
    changes=[]
    for m in mb['mats']:
        mat=B._cs(m['name'])
        if not (mat.startswith(b'Mat_Wep') or mat==b'Mat_Acc'):continue
        names={B._cs(e[4:]).split(b'_')[-1]:B._cs(e[4:]) for e in m['texs']}
        assert names[b'BC'] in T
        tb=T[names[b'BC']]
        cmn=tb.name[:-2]+b'CM'
        tc=T.get(cmn)
        bc=pixels(tb)
        cm=pixels(tc) if tc else np.zeros_like(bc)
        if not tc:cm[:,:,3]=255
        em=T.get(names.get(b'EM'))
        light=pixels(em)[:,:,:3].max(2) if em else np.zeros(bc.shape[:2],'u1')
        if light.shape!=bc.shape[:2]:
            light=np.asarray(Image.fromarray(light).resize((tb.w,tb.h),Image.Resampling.NEAREST))
        if cm.shape!=bc.shape:
            cm=np.array(Image.fromarray(cm).resize((tb.w,tb.h),Image.Resampling.NEAREST))
        use=coverage(data,tb.w,tb.h,mat.decode() if len(mb['mats'])>1 else '')
        paint=mask(bc,cm,light,use)
        if not paint.any():continue
        changes.append((tb.name.decode(),int((paint&use).sum())))
        color=bc[paint,:3].astype('f')
        shade=color@np.array([.299,.587,.114],dtype='f')
        value=(np.maximum(158,shade.mean())*(np.maximum(shade,1)/max(1,shade.mean()))**.85).clip(12,255)
        bc[paint,:3]=value[:,None].round().astype('u1')
        cm[paint,:3]=[255,0,0]
        encode(tb,bc,paint)
        if not tc:
            tc=copy.copy(tb);tc.name=cmn;tc.brti=bytearray(tb.brti)
            bx['texs'].append(tc)
            bx['order'].insert(bx['order'].index(tb.name),cmn)
        if (tc.w,tc.h)!=(tb.w,tb.h):
            cm=np.array(Image.fromarray(cm).resize((tc.w,tc.h),Image.Resampling.BOX))
            paint=np.array(Image.fromarray(paint.astype('u1')*255).resize((tc.w,tc.h),Image.Resampling.BOX))>=128
        encode(tc,cm,paint if cmn in T else None)
        assert (pixels(tc)[paint,0]>127).mean()>.85,cmn
        if b'ChangeColorR0' not in [p[0] for p in m['params']]:
            m['shader']={b'Dress':b'Dress_ColorMask',b'DressEM':b'Dress_ColorMaskEM'}.get(m['shader'],m['shader'])
            assert b'ColorMask' in m['shader'],mat
            at=next((i for i,p in enumerate(m['params']) if p[0].startswith((b'Dissolve',b'Emission'))),len(m['params']))
            m['params'][at:at]=[(b'ChangeColor'+c+b'0',[1.,1.,1.],None) for c in (b'R',b'G',b'B')]
        if not any(B.I(e,0)==0xc06202d8 and B._cs(e[4:])==cmn for e in m['texs']):
            key=next(e[44:52] for e in m['texs'] if B._cs(e[4:])==tb.name)
            m['texs']=[e for e in m['texs'] if not B._cs(e[4:]).endswith(b'_CM')]
            m['texs'].insert(3,B.matb_tex_entry(0xc06202d8,cmn,key))
        assert any(B.I(e,0)==0xc06202d8 and B._cs(e[4:])==cmn for e in m['texs'])
    if not changes:return [],[]
    bx['texs'].sort(key=lambda t:t.name)
    new=B.bfres_replace_bntx(data,B.bntx_build(bx))
    _,u,v=B.bfres_bntx(new)
    orig=B.bntx_parse(data[o:o+n])
    after={t.name:t.data for t in B.bntx_parse(new[u:u+v])['texs']}
    assert all(t.data==after[t.name] for t in orig['texs'] if not t.name.endswith((b'_CM',b'_BC')))
    return changes,[new,B.matb_build(mb)]

def make(out):
    paths=sorted({p.relative_to(d).as_posix() for d in (base,old,native,out) for name in ('W','S') for p in (d/'romfs/Character'/name).rglob('*.bfres.zst')})
    def process(rel):
        inputs=[rel,rel.replace('.bfres.','.matb.')]
        data=[]
        for r in inputs:
            p=next((d/r for d in (out,native,old,base) if (d/r).is_file()),None)
            if not p:
                assert 'W8_000' in r
                return [],[]
            data.append(decode(p.read_bytes()))
        token=sha(Path(__file__).read_bytes().replace(b'\r',b'')+b''.join(data))
        target=cache/token
        stamp=target/'built.json'
        if stamp.exists():return json.loads(stamp.read_text())
        try:changes,files=build(*data)
        except Exception:
            print('Failed',rel,flush=True)
            raise
        packed=[]
        for r,b,before in zip(inputs,files,data):
            if b==before:continue
            p=target/r
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(zstandard.ZstdCompressor(level=8).compress(b))
            packed.append([r,token,sha(before),sha(b)])
        target.mkdir(exist_ok=True,parents=True)
        stamp.write_text(json.dumps([changes,packed]))
        return changes,packed
    saved=sys.modules.get('resdic')
    try:
        sys.modules['resdic']=mv.resdic
        with ThreadPoolExecutor(max_workers=3) as pool:
            rows=list(pool.map(process,paths))
    finally:sys.modules['resdic']=saved
    changed=[r for c,_ in rows for r in c]
    report('painted.csv','Atlas UVTexels',changed)
    print(len(paths),'models checked,',len(changed),'painted materials')
    return [r for _,files in rows for r in files]

def expand(dest,ledger):
    out=dest/'Mods'
    backup=dest/'before-accents'
    for rel,token,before,after in make(out):
        p=out/rel
        stock=ancestor(rel)
        indices=[i for i,r in enumerate(ledger) if r[:2]==('Mods',rel)]
        if indices:
            [i]=indices
            r=ledger[i]
            assert r[-1]==before and sha(decode(p.read_bytes()))==before
            q=backup/rel
            q.parent.mkdir(exist_ok=True,parents=True)
            if not q.exists():q.write_bytes(p.read_bytes())
            assert sha(decode(q.read_bytes()))==before
            ledger[i]=(*r[:2],'extended handle mask',*r[3:-1],after)
        else:
            assert not p.exists()
            ledger.append(('Mods',rel,'new handle mask',sha(decode(stock.read_bytes())) if stock.exists() else '-',before,'-',after))
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes((cache/token/rel).read_bytes())
        assert sha(decode(p.read_bytes()))==after

if __name__=='__main__':make(work/(work/'latest.txt').read_text().strip()/'Mods')
