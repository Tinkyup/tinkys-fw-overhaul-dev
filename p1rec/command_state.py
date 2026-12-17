"""Add roster-specific command state to saved Variable sections, preserving row numbers.
After older Variable/Person scripts. No direct save edits. R stores phase origin, D the tome.
"""
import sys, struct, shutil
from pathlib import Path
root = Path('/home/claude')
sys.path[:0] = [str(root), str(root/'gd'), str(root/'work72')]
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell

def inspect(raw):
    k = IsFile(raw)
    s = Schema(k)
    i = s.inst[0]
    t = s.types[i['type']]
    b, size = i['rows'], t['rs']
    sections = k.label_at()
    result = {}
    for j in range(i['count']):
        o = b+j*size
        if o in sections:
            sec = sections[o]
        assert struct.unpack_from('<H', k.data, o+16)[0] == j
        number = struct.unpack_from('<H', k.data, o+22)[0]
        assert number not in result
        result[number] = (sec, [cell(k,o,f) for f in t['fields']])
    assert list(result) == sorted(result)
    return k, i, t, result

def pair_limits(raw):
    # Opening item occupies bits 17..31. Keep all current IDs in the signed
    # positive range without changing the saved variable numbers or defaults.
    k,i,t,rows=inspect(raw)
    changed=False
    assert t['fields'][3][:2]==('最大値','int')
    for j,(section,r) in enumerate(rows.values()):
        if section=='状況' and r[0] and r[0].startswith('PID_') and r[0].endswith('_D'):
            assert r[3] in (99999,0x7fffffff)
            if r[3]==0x7fffffff:continue
            changed=True
            r[3]=0x7fffffff
            struct.pack_into('<i',k.data,i['rows']+j*t['rs']+t['fields'][3][3],r[3])
    if not changed:return raw
    out=k.encode()
    assert inspect(out)[3]==rows
    return out

def ensure_state(raw,roster):
    groups={'状況':[pid+'_D' for pid in roster],'限定':[pid+'_R' for pid in roster]}
    existing={r[0] for _,r in inspect(raw)[3].values()}
    if all(n in existing for names in groups.values() for n in names):return pair_limits(raw)
    k, i, t, old = inspect(raw)
    b, size = i['rows'], t['rs']
    assert size == 104
    numbers = list(old)
    template = next(j for j, (_, fields) in enumerate(old.values()) if fields[0]=='FW_周回')
    row = bytes(k.data[b+template*size:b+(template+1)*size])
    assert [a-b-template*size for a in k.ptr if b+template*size<=a<b+(template+1)*size] == [32]
    expected = old.copy()
    adds = []
    for section, names in groups.items():
        names=[n for n in names if n not in existing]
        if not names:continue
        free = [(j,v) for j in range(1,len(numbers)) if old[numbers[j-1]][0]==old[numbers[j]][0]==section
                for v in range(numbers[j-1]+1,numbers[j])]
        assert len(free)>=len(names)
        for (j,v),name in zip(free,names):
            adds.append((j,v,name))
            expected[v]=(section,[name,0,0,99999,[],0,0,[],0,0,0,0,1])
    assert len({r[0] for _,r in expected.values()}) == len({r[0] for _,r in old.values()}) + len(adds)
    at = i['at']
    for j,v,name in sorted(adds,reverse=True):
        a=b+j*size
        k.insert(a,size)
        if at>=a: at+=size
        k.data[a:a+size]=row
        k.set_ptr(a+32,('s',name))
        struct.pack_into('<H',k.data,a+22,v)
        struct.pack_into('<i',k.data,a+48,99999)
    for j in range(len(expected)):
        struct.pack_into('<H',k.data,b+j*size+16,j)
    struct.pack_into('<H',k.data,at+18,len(expected))
    out=k.encode()
    assert inspect(out)[3]==expected
    print(len(old),'unchanged rows,',len(adds),'new saved variables')
    return pair_limits(out)

if __name__=='__main__':
    game=root/'out143/04007EF01F8AE000/Mods/romfs/GameData'
    path=game/'Variable.bin'
    p=SK(game/'Person.bin')
    roster=sorted(pid for pid in p.rows if pid and p.get(pid,3)&1)
    raw=path.read_bytes()
    out=ensure_state(raw,roster)
    if out!=raw:
        backup=root/'p1rec'/('Variable.before_commandstate%s.bin'%len(roster))
        if not backup.exists():shutil.copyfile(path,backup)
        assert backup.read_bytes()==raw
        temp=path.with_suffix('.candidate')
        temp.write_bytes(out)
        temp.replace(path)
