"""Execute the optional aura selector. Verify final models, LODs and emission."""
from battle import *
import test_outfits as t
from audit_accents import coverage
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
    d=decode((out/'Mods'/path(k,'bfres')).read_bytes())
    m=decode((out/'Mods'/path(k,'matb')).read_bytes())
    assert B.matb_build(B.matb_parse(m[:-56]))==m[:-56]
    dress=B.matb_parse(m[:-56])['mats'][1]
    assert next(v for p,v,_ in dress['params'] if p==b'EmissionColor')==rgb
    _,o,n=B.bfres_bntx(d)
    tex={q.name:q for q in B.bntx_parse(d[o:o+n])['texs']}
    assert all(B._cs(e[4:]) in tex for e in dress['texs'])
    tx=tex[('CD_'+k+'_EM').encode()]
    glow=B.astc_decode(B.level_blocks(tx,0),False)[:,:,:3].max(2)
    lit=(coverage(d,tx.w,tx.h,'Mat_Dress')&(glow>20)).sum()
    assert lit>100
    v=armour.vert(d,1)
    for j in range(5):
        q=B.Q(d,armour.sh(d,1)+24)+56*j
        idx=np.frombuffer(d,'<u2',B.I(d,q+44),armour.pool(d)+B.I(d,q+32)).astype('i4')+B.I(d,q+48)
        assert max(idx)<len(v) and B.I(d,B.Q(d,q)+4)==len(idx)
        assert B.I(d,B.Q(d,q+24))==2*len(idx)
    print(k,w,rgb,lit,'lit texels, both string layouts and 5 LODs passed')
