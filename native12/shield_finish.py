"""Target two shield materials after the handle-color pass."""
import copy
import struct
import sys

import numpy as np
from scipy.ndimage import label,binary_dilation,binary_erosion
from accents import encode,pixels
from common import sha,decode,zstandard
from braids import mv
from divine import B,path,read


def shield(k,ext):
    return f'romfs/Character/S/{k}/S_{k}.{ext}.zst'


def maps(b):
    _,o,n=B.bfres_bntx(b)
    bx=B.bntx_parse(b[o:o+n])
    return bx,{t.name[-2:]:t for t in bx['texs']}


def rebuild(b,bx):
    saved=sys.modules.get('resdic')
    try:
        sys.modules['resdic']=mv.resdic
        bx['texs'].sort(key=lambda t:t.name)
        new=B.bfres_replace_bntx(b,B.bntx_build(bx))
        B.bfres_check(new)
        return new
    finally:
        if saved is None:sys.modules.pop('resdic',None)
        else:sys.modules['resdic']=saved


def silver(out,b,m):
    mb=B.matb_parse(m)
    a=mb['mats'][0]
    if B._cs(a['name'])==b'Mat_Wep':return b,m
    assert a['shader']==b'Dress_ColorMask' and b.count(b'Mat_Acc')==3 and m.count(b'Mat_Acc')==1
    bx,T=maps(b)
    mask=pixels(T[b'CM'])[:,:,0]>99
    bc=pixels(T[b'BC'])
    assert 23000<mask.sum()<26000
    shade=bc[mask,:3]@np.array([.299,.587,.114])
    bc[mask,:3]=np.clip(174*(shade[:,None]/shade.mean())**.85,16,255).round()
    encode(T[b'BC'],bc,mask)
    new=bytearray(rebuild(b,bx).replace(b'Mat_Acc',b'Mat_Wep'))
    # The FMDL shape and material keys both contain Mat_Acc. Recreate
    # the lookup links for the new keys, retaining all original offsets.
    for off in (1560,1616):
        keys=[r[3].replace('Mat_Acc','Mat_Wep') for r in mv.resdic.read(b,off)[1:]]
        for j,row in enumerate(mv.resdic.build(keys)):
            struct.pack_into('<IHH',new,off+8+j*16,*row)
        assert [r[3] for r in mv.resdic.read(new,off)[1:]]==keys
    for k,v,_ in a['params']:
        if k.startswith(b'ChangeColor'):v[:]=[1.,1.,1.]
    a['name']=a['name'].replace(b'Mat_Acc',b'Mat_Wep')
    return bytes(new),B.matb_build(mb)


def verify_silver(out,b,m):
    a=B.matb_parse(m)['mats'][0]
    assert B._cs(a['name'])==b'Mat_Wep' and a['shader']==b'Dress_ColorMask'
    assert [v for k,v,_ in a['params'] if k.startswith(b'ChangeColor')]==[[1.,1.,1.]]*3
    assert [s[0] for s in B.bfres_shapes(b)]==['S_004__Mat_Wep','ShadowModel__Mat_Wep']
    _,T=maps(b)
    mask=pixels(T[b'CM'])[:,:,0]>99
    rgb=pixels(T[b'BC'])[binary_erosion(mask,iterations=3),:3].astype('i2')
    print('Silver shield, unit-color mask',mask.sum(),'base RGB',rgb.mean(0))
    assert np.ptp(rgb.mean(0))<3
    assert any(B.I(e,0)==0xc06202d8 and B._cs(e[4:])==b'S_004_CM' for e in a['texs'])


def jurah(out):
    mat=B.matb_parse(read(out,path('002x','matb')))
    [a]=[s for s in mat['mats'] if B._cs(s['name'])==b'Mat_Dress']
    values={n:v for n,v,_ in a['params'] if n.startswith(b'Emission')}
    assert set(values)=={b'EmissionAlpha',b'EmissionIntensity',b'EmissionColor'}
    return values


def gems(mask):
    y,x=np.ogrid[:1024,:1024]
    # Jewel and two four-petal rosettes only. The other blue panels are
    # separate UV islands, including the pair on the inner grip.
    ids,n=label((mask>99)&(x<195)&(y>462))
    areas=np.bincount(ids.ravel())
    good=np.flatnonzero(areas>1000)[1:]
    assert len(good)==9
    return np.isin(ids,good)


def mirror(out,b,m):
    mb=B.matb_parse(m)
    a=mb['mats'][0]
    bx,T=maps(b)
    if b'EM' in T:return b,m
    assert a['shader']==b'Dress_ColorMask'
    ref=jurah(out)
    cm=pixels(T[b'CM'])
    mask=gems(cm[:,:,0])
    cm[mask,:3]=0
    encode(T[b'CM'],cm,mask)
    t=copy.copy(T[b'NM'])
    t.brti=bytearray(t.brti)
    t.name=b'S_008_EM'
    assert t.fmt==0x3401
    img=np.zeros_like(cm)
    img[:,:,3]=255
    shade=pixels(T[b'BC'])[mask,:3].mean(1)
    img[mask,:3]=np.clip(191+(shade[:,None]-shade.mean())*.15,170,198)
    encode(t,img)
    bx['texs'].append(t)
    bx['order'].insert(bx['order'].index(T[b'BC'].name),t.name)
    a['shader']=b'Dress_ColorMaskEM'
    a['params'].extend((key,v,None) for key,v in ref.items())
    bc=next(e for e in a['texs'] if B._cs(e[4:])==T[b'BC'].name)
    a['texs'].append(B.matb_tex_entry(0xb1c155ee,t.name,bc[44:52]))
    result=rebuild(b,bx)
    _,new=maps(result)
    sample=pixels(new[b'EM'])[:,:,0]
    assert (sample[mask]>100).mean()>.985
    assert sample[~binary_dilation(mask,iterations=4)].max()<80
    assert np.count_nonzero(pixels(new[b'CM'])[mask,0]>100)<mask.sum()*.01
    return result,B.matb_build(mb)


def verify_mirror(out,b,m):
    a=B.matb_parse(m)['mats'][0]
    assert a['shader']==b'Dress_ColorMaskEM'
    assert {k:v for k,v,_ in a['params'] if k.startswith(b'Emission')}==jurah(out)
    assert any(B.I(e,0)==0xb1c155ee and B._cs(e[4:])==b'S_008_EM' for e in a['texs'])
    _,T=maps(b)
    em=pixels(T[b'EM'])[:,:,0]
    assert np.all(em[:462]==0) and np.all(em[:,200:]==0)
    mask=gems(em)
    assert 25000<mask.sum()<28000 and np.percentile(em[mask],10)>158
    print('Ice Mirror, center + eight petals',mask.sum(),'p90',np.percentile(em[mask],90),jurah(out))


def expand(dest,ledger):
    out=dest/'Mods'
    for k,fn,check in [('004',silver,verify_silver),('008',mirror,verify_mirror)]:
        paths=[shield(k,ext) for ext in ('bfres','matb')]
        before=[read(out,rel) for rel in paths]
        after=fn(out,*before)
        assert fn(out,*after)==after
        check(out,*after)
        if tuple(before)==after:continue
        old,new=(maps(x[0])[1] for x in (before,after))
        for channel,t in old.items():
            if channel!=(b'BC' if k=='004' else b'CM'):assert t.data==new[channel].data
        for rel,raw,updated in zip(paths,before,after,strict=True):
            p=out/rel
            [i]=[i for i,r in enumerate(ledger) if tuple(r[:2])==('Mods',rel)]
            row=ledger[i]
            assert sha(raw)==row[-1]
            backup=dest/'before-shields'/rel
            backup.parent.mkdir(exist_ok=True,parents=True)
            if not backup.exists():backup.write_bytes(p.read_bytes())
            assert decode(backup.read_bytes())==raw
            p.write_bytes(zstandard.ZstdCompressor(level=12).compress(updated))
            assert decode(p.read_bytes())==updated
            ledger[i]=(*row[:-1],sha(updated))
