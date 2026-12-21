"""Execute the optional aura selector. Verify final models, LODs and emission."""
from battle import *
import test_outfits as t
from audit_accents import coverage
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--legacy-panels',action='store_true',help='Check the retired fixed-count panel studies')
models=parser.add_mutually_exclusive_group()
models.add_argument('--kalla-model',type=Path,help='Validate an offline body against the staged materials')
models.add_argument('--models',type=Path,help='Validate a directory of all three offline bodies')
study=parser.parse_args()
out=work/(work/'latest.txt').read_text().strip()
blob=(out/'Candidates/Divine Glow Follows Colors.ips.disabled').read_bytes()
for i in range(5,len(blob)-4,10):
    a,n=struct.unpack_from('>IH',blob,i)
    assert n==4
    t.u.mem_write(a-256,blob[i+6:i+10])
with (work/'relocations.csv').open(encoding='utf-8-sig') as f:
    site=next(int(r['New'],16) for r in csv.DictReader(f) if r['Old']=='0x1233250')
def tint(name,long,expected):
    obj=0x2100000
    t.setr(19,obj)
    s=name.encode()
    if long:
        t.put(obj+184,49);t.put(obj+192,len(s));t.put(obj+200,obj+256)
        t.u.mem_write(obj+256,s+bytes(1))
    else:t.u.mem_write(obj+184,bytes([len(s)*2])+s+bytes(1))
    for j in range(3):t.u.reg_write(t.UC_ARM64_REG_S8+j,0x3f800000)
    t.run(site,site+4)
    assert [t.u.reg_read(t.UC_ARM64_REG_S8+j) for j in range(3)]==list(struct.unpack('<III',struct.pack('<fff',*expected)))
for k,_,pid,w,bone in looks:
    rgb=emission(out/'Mods',w)
    for mode in (True,False):
        tint(body(k),mode,rgb)
        tint('CD_0'+k[1:],mode,[1]*3)
    model=out/'Mods'/path(k,'bfres')
    if study.models:model=study.models/model.name
    elif k=='x07' and study.kalla_model:model=study.kalla_model
    d=decode(model.read_bytes())
    m=decode((out/'Mods'/path(k,'matb')).read_bytes())
    material=m[:-56] if study.legacy_panels or k=='x04' else m
    assert B.matb_build(B.matb_parse(material))==material
    dress=B.matb_parse(material)['mats'][1]
    assert next(v for p,v,_ in dress['params'] if p==b'EmissionColor')==rgb
    _,o,n=B.bfres_bntx(d)
    tex={q.name:q for q in B.bntx_parse(d[o:o+n])['texs']}
    assert all(B._cs(e[4:]) in tex for e in dress['texs'])
    tx=tex[('CD_'+k+'_EM').encode()]
    glow=B.astc_decode(B.level_blocks(tx,0),False)[:,:,:3].max(2)
    lit=(coverage(d,tx.w,tx.h,'Mat_Dress')&(glow>20)).sum()
    assert lit>100
    if not study.legacy_panels:
        # The fitted outfits use independent UV layouts and per-part LODs.
        # Bind the Blender export checks to the exact files being packaged.
        import battle_fit12 as fit
        from clearance import expected
        export=decode((fit.folder/model.name).read_bytes())
        assert d==(export if study.models else expected(out/'Mods',k,export))
        assert m==decode((fit.folder/f'CD_{k}.matb.zst').read_bytes())
        table=(out/'Mods/romfs/GameData/AssetTable.bin').read_bytes()
        assert table==fit.bindings()[1]
        fit.check(k,dict(values(IsFile(table),1)))
        print(k,w,rgb,lit,'lit texels and both string layouts passed')
        continue
    v=armour.vert(d,1)
    weights=v[:,:16].view('<f4')
    assert np.isfinite(armour.coords(v)).all() and np.isfinite(armour.uv(v)).all()
    assert np.allclose(weights.sum(1),1,atol=.01)
    assert (v[:,36:40][weights>0]<len(armour.slots(d))).all()
    triangles=1792 if k=='x07' else 3200
    reference=None
    for j in range(5):
        q=B.Q(d,armour.sh(d,1)+24)+56*j
        idx=np.frombuffer(d,'<u2',B.I(d,q+44),armour.pool(d)+B.I(d,q+32)).astype('i4')+B.I(d,q+48)
        assert max(idx)<len(v) and B.I(d,B.Q(d,q)+4)==len(idx)
        assert B.I(d,B.Q(d,q+24))==2*len(idx)
        panel=idx[-triangles*3:].reshape(-1,3)
        assert np.all(armour.uv(v)[panel,1]>.5)
        if reference is None:
            reference=v[panel]
            a,b,c=armour.coords(v)[panel].transpose(1,0,2)
            normal=np.cross(b-a,c-a)
            assert np.all(np.linalg.norm(normal,axis=1)>1e-9)
            def unpack(offset):
                raw=v[:,offset:offset+4].copy().view('<u4').ravel()
                return (((raw[:,None]>>np.array([0,10,20]))+512)%1024-512)/511.
            n,tan=unpack(28)[panel],unpack(32)[panel]
            assert np.all((n*normal[:,None,:]).sum(2)>0)
            for axis in [n,tan]:
                assert np.allclose(np.linalg.norm(axis,axis=2),1,atol=.002)
            assert np.max(np.abs((n*tan).sum(2)))<.004
        assert np.array_equal(reference,v[panel])
    print(k,w,rgb,lit,'lit texels, both string layouts and 5 LODs passed')
