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


def expand(dest,ledger):
    out=dest/'Mods'
    for k,fn,check in [('004',silver,verify_silver)]:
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
