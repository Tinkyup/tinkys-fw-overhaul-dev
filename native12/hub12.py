"""Preserve the native Anna check, god quests and shop callbacks."""
from common import *
import copy
sys.path.append(str(root/'asf'))
import asf
def read(raw):
    tmp=work/'check.asf'
    tmp.write_bytes(raw)
    t=asf.load(str(tmp))
    assert asf.dump(t)==raw
    return t
def merge(rel,a,b,m):
    old,new,custom=map(read,(a,b,m))
    if rel.endswith('/Hub_000.bin.zst'):
        assert new['ufuncs'][0][1]['name']==b'IsJoinPid'
        assert new['ustrings'][0]=='PID_アンナ'.encode()
        assert new['funcs'][0]['bc'][8]==[13,3] and asf.OPS[13][0]=='JNZ'
        return None,'inherit native Anna join check'
    assert rel.endswith('Hub_000_Part3.bin.zst')
    assert old['utypes']==new['utypes']==custom['utypes']
    assert old['binds']==new['binds']
    indices={}
    for kind in ('ustrings','ufuncs','binds'):
        assert custom[kind][:len(old[kind])]==old[kind]
        for j,val in enumerate(custom[kind]):
            if val not in new[kind]:
                if j<len(old[kind]):continue
                new[kind].append(val)
            indices[kind,j]=new[kind].index(val)
    names=[f['name'] for f in new['funcs']]
    assert len(custom['funcs'])==47 and len(old['funcs'])==38
    for f in copy.deepcopy(custom['funcs'][38:]):
        assert f['name'].startswith(b'FW') and f['name'] not in names
        for op in f['bc']:
            name=asf.OPS[op[0]][0]
            if name=='PGA':
                assert op[1]%2==0
                op[1]=indices['ustrings',op[1]//2]*2
            elif name in ('CALLSYS','CALL'):op[1]=indices['ufuncs',op[1]]
            elif name=='CALLBND':op[1]=indices['binds',op[1]]
            elif name=='ALLOC':
                assert op[1:]==[0,3] and indices['ufuncs',3]==3
            else:assert name in ('RET','SUSPEND','JLowZ','PSF','VAR','GETOBJ')
        new['funcs'].append(f)
        new['gfuncs'].append(f)
    for j,pos in ((20,69),(37,59)):
        orig=old['funcs'][j]
        target=new['funcs'][names.index(orig['name'])]
        bc=custom['funcs'][j]['bc']
        assert target['bc']==orig['bc']==bc[:pos]+bc[pos+1:]
        assert bc[pos][0]==9
        target['bc'].insert(pos,[9,indices['ufuncs',bc[pos][1]]])
    raw=asf.dump(new)
    check=read(raw)
    assert len(check['funcs'])==53
    assert all(f['bc']==g['bc'] for f,g in zip(new['funcs'],check['funcs']))
    return raw,'native quests + Fortuna and Credna shops'
