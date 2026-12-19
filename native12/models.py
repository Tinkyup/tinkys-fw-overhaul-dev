from common import *
import bfresw as B

def compare(rel,native_data,mod):
    if rel.endswith('.matb.zst'):
        mats=B.matb_parse(mod)
        assert B.matb_build(mats)==mod
        assert any({b'ChangeColorR0',b'ChangeColorG0',b'ChangeColorB0'} <= {p[0] for p in mat['params']} for mat in mats['mats']),rel
        return 'RGB parameters verified'
    assert rel.endswith('.bfres.zst')
    def textures(data):
        B.bfres_check(data)
        _,o,n=B.bfres_bntx(data)
        return {t.name:t.data for t in B.bntx_parse(data[o:o+n])['texs']}
    before,after=map(textures,(native_data,mod))
    assert before.keys()<=after.keys()
    changed=[k for k,v in after.items() if before.get(k)!=v]
    assert changed and all(k.endswith((b'_BC',b'_CM')) for k in changed),(rel,changed)
    return 'verified changed textures '+','.join(k.decode() for k in changed)
