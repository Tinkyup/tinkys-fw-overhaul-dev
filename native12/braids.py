"""Theodora's long inner braids. Generate private gameplay copies from read-only assets."""
from tables12 import *
import numpy as np
import zlib
sys.path.insert(0,str(root/'capework'))
import mount_variant as mv
import skl,ud
# The table writer has already loaded the unrelated byte-key resdic module.
from capework import resdic as model_dic
mv.resdic=model_dic

names={'HR_022y':'HR_022q','HR_022k':'HR_022r'}
def path(k,ext):
    return f'romfs/Character/HR/{k[3:]}/{k}.{ext}.zst'
extra={path(k,e) for k in names.values() for e in ('bfres','matb')}

def variant(src,new):
    def read(ext):
        rel=path(src,ext)
        assert not (native/rel).exists(), 'Recheck native hair changes'
        return decode(ancestor(rel).read_bytes())
    original=read('bfres')
    d=bytearray(original)
    world={}
    changed=set()
    for j,b in enumerate(skl.bones(d)[0]):
        parent=world.get(b['parent'],np.eye(3))
        world[j]=parent@mv.mat(b['r'])
        if b['name'] not in ('Jnt_L_ClothHR1__Zl_00','Jnt_R_ClothHR1__Zr_00'):continue
        # +Y is up, -Z is behind. Preserve the attachment and inverse binds.
        R=parent.T@mv.mat(np.radians([7.,0.,0.]))@world[j]
        e=mv.eul(R)
        assert np.allclose(mv.mat(e),R,atol=1e-6)
        off=b['srt_off']+12
        struct.pack_into('<3f',d,off,*e)
        changed.update(range(off,off+12))
        [(v,p)]=[(v,p) for n,_,v,p in ud.userdata(d,b['off']) if n=='cloth_param']
        assert np.allclose(v,[.6,.2])
        struct.pack_into('<f',d,p+4,.6)
        changed.update(range(p+4,p+8))
    assert len(changed)==32 and all(i in changed for i,(a,b) in enumerate(zip(original,d)) if a!=b)
    mv.rename(d,src.encode(),new.encode())
    m=read('matb')
    crc=struct.pack('<I',zlib.crc32(src.encode()))
    i=m.index(crc)
    assert i>=4
    mv.LO[src]=struct.unpack_from('<I',m,i-4)[0]
    mv.SRCNAME[new]=src
    before,after=mv.texkey(src),mv.texkey(new)
    assert m.count(before)==m.count(src.encode())==3
    result=m.replace(before,after).replace(src.encode()+b'_',new.encode()+b'_')
    assert result.count(after)==3 and src.encode() not in result+d
    assert len(result)==len(m) and len(d)==len(original)
    return {'bfres':bytes(d),'matb':result}

def route(raw):
    f=IsFile(raw)
    i,t=sheet(f,0)
    os_=offsets(f,0)
    fs=t['fields']
    assert fs[4][:2]==('髪モデル','string')
    models=[cell(f,o,fs[4]) for o in os_]
    assert not set(names.values()).intersection(models)
    a,b=[models.index(k) for k in names]
    cond=[cell(f,os_[r],fs[0]) for r in (a,b)]
    assert b==a+1 and cond==[[['AID_セオドラ','FWT3']],
        [['AID_セオドラ','FWT3',x] for x in ('女性兵前方干渉','女性兵後方干渉')]]
    assert not key(f,os_[b]) and not any(cell(f,os_[b],q) for j,q in enumerate(fs) if j not in (0,4))
    # Insert hair-only rules before more specific costume, hub and story overrides.
    rows=Merger(f,IsFile(raw)).insert_rows(i['name'],None,[os_[b]]*2,t['rs'],at_index=b+1)
    obj=SK.__new__(SK)
    obj.K=f;obj.F=fs;obj.rows=dict(enumerate(rows));obj.log=[]
    for j,k in enumerate(names.values()):
        obj.nested(j,0,[r+['!デモ','!劇場'] for r in cond[j]])
        obj.sptr(j,4,k)
    result=f.encode()
    test=IsFile(result)
    oldrows=values(IsFile(raw),0)
    newrows=values(test,0)
    assert newrows[:b+1]+newrows[b+3:]==oldrows
    for j,k in enumerate(names.values()):
        o=offsets(test,0)[b+1+j]
        assert cell(test,o,fs[4])==k and cell(test,o,fs[0])==[r+['!デモ','!劇場'] for r in cond[j]]
    return result

def expand(dest,ledger):
    table='romfs/GameData/AssetTable.bin'
    out=dest/'Mods'
    backup=dest/'before-braids.bin.bak'
    if not backup.exists():backup.write_bytes((out/table).read_bytes())
    raw=backup.read_bytes()
    result=route(raw)
    assert (out/table).read_bytes() in (raw,result)
    (out/table).write_bytes(result)
    [i]=[i for i,r in enumerate(ledger) if r[:2]==('Mods',table)]
    r=ledger[i]
    ledger[i]=(*r[:2],'merged + Theodora braids',*r[3:-1],sha(result))
    for src,new in names.items():
        for ext,data in variant(src,new).items():
            rel=path(new,ext)
            assert not (native/rel).exists() and not ancestor(rel).exists()
            p=out/rel
            p.parent.mkdir(exist_ok=True,parents=True)
            assert not p.exists() or decode(p.read_bytes())==data
            p.write_bytes(zstandard.ZstdCompressor(level=8).compress(data))
            assert decode(p.read_bytes())==data
            entry=('Mods',rel,'Theodora '+src,'-','-','-',sha(data))
            if entry not in ledger:ledger.append(entry)
