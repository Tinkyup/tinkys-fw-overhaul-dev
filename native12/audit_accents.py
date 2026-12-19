"""Read-only census of stock and installed weapon/shield mask bindings."""
from common import *
import bfresw as B
import numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor

oc=game/'ObeliskChamber-0.2.0'
roots=[base/'romfs',old/'romfs',native/'romfs',oc/'mods/Mods/romfs']
prior=[*roots[:2],oc/'mods-131072/Mods/romfs']
def resolve(layers,path):
    return next((d/path for d in reversed(layers) if (d/path).is_file()),None)
def text(b):return b.split(b'\0')[0].decode()
def texture(t):
    if t.fmt not in (0x3406,0x3401):raise ValueError(hex(t.fmt))
    return B.astc_decode(B.level_blocks(t,0),t.fmt==0x3406)[:t.h,:t.w,:3]
def textures(data):
    _,o,n=B.bfres_bntx(data)
    return {t.name.decode():t for t in B.bntx_parse(data[o:o+n])['texs']}
def coverage(data,w,h,material):
    # Estimate UV coverage at mip 0. Clip and repeat triangles at UV seams.
    im=Image.new('1',(w,h))
    draw=ImageDraw.Draw(im)
    for name,_,uv,tri,_ in B.bfres_shapes(data):
        if name.startswith('ShadowModel') or material and not name.endswith('__'+material):continue
        for poly in (uv[tri]*[w,h]).tolist():
            x,y=zip(*poly)
            for i in range(int(min(x)//w),int(max(x)//w)+1):
                for j in range(int(min(y)//h),int(max(y)//h)+1):
                    draw.polygon([(a-i*w,b-j*h) for a,b in poly],1)
    return np.asarray(im)
def measure(data,T,bc,cm,em,material):
    b=texture(T[bc])
    h,w=b.shape[:2]
    def peak(k):
        if not k:return np.zeros((h,w),dtype=np.uint8)
        return np.asarray(Image.fromarray(texture(T[k]).max(axis=2)).resize((w,h),Image.Resampling.NEAREST))
    mask=peak(cm)
    emit=peak(em)
    use=coverage(data,w,h,material)
    if not use.any():raise ValueError('empty UV')
    r,g,blue=b.transpose(2,0,1).astype(np.int16)
    high=b.max(2)
    color=(high>=90)&(high-b.min(2)>=48)
    fixed=use&(mask<32)&(emit<32)
    cyan=(blue>=105)&(blue-r>=50)&(g-r>=24)&(blue>=g)
    return [int(x.sum()) for x in (use,use&(mask>=128),fixed&color,fixed&cyan,use&(emit>=32))]
def inspect(rel):
    model=rel.name.split('.')[0]
    matrel=rel.with_name(model+'.matb.zst')
    files=[resolve(roots,p) for p in (rel,matrel)]
    oldfiles=[resolve(prior,p) for p in (rel,matrel)]
    source='+'.join(('mod' if p and roots[-1] in p.parents else 'game' if p else 'missing') for p in files)
    head=[model,source,all(p and q and (p==q or decode(p.read_bytes())==decode(q.read_bytes())) for p,q in zip(files,oldfiles))]
    if files[1] is None:
        return [head+['']*11+['no material file']]
    result=[]
    try:
        data,raw=(decode(p.read_bytes()) for p in files)
        mats=B.matb_parse(raw)['mats']
        T=textures(data)
    except Exception as e:
        return [head+['']*11+['file '+type(e).__name__+str(e)[:75]]]
    for m in mats:
        names=[text(t[4:]) for t in m['texs']]
        def find(s):return next((n for n in names if n.endswith('_'+s)),'')
        bc,cm,em=map(find,('BC','CM','EM'))
        slot=any(struct.unpack_from('<I',t)[0]==0xc06202d8 and text(t[4:])==cm for t in m['texs'])
        params=b'ChangeColorR0' in [p[0] for p in m['params']]
        bound=bool(cm and cm in T and slot and params and b'ColorMask' in m['shader'])
        note=''
        stats=['']*5
        try:
            if not bc or bc not in T:note='missing BC'
            else:stats=measure(data,T,bc,cm if bound else '',em,text(m['name']) if len(mats)>1 else '')
        except Exception as e:note=type(e).__name__+' '+str(e)[:65]
        result.append(head+[text(m['name']),m['shader'].decode(),bc,cm,em,bound,*stats,note])
    return result
if __name__=='__main__':
    paths=sorted({p.relative_to(d) for d in roots for sub in ('W','S') for p in (d/'Character'/sub).rglob('*.bfres.zst')})
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=[r for group in pool.map(inspect,paths) for r in group]
    report('accent-audit.csv','Model Source SameAs131072 Material Shader BC CM EM Bound Covered Masked FixedColour FixedCyan Emissive Note',rows)
    print(len(paths),len(rows),collections.Counter(r[-1] for r in rows).most_common(8))
    for r in rows:
        if r[0]=='W5_004':print(r)

