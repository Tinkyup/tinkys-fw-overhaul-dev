"""Compose native overlays without changing local row indices or save labels."""
from tables12 import *

def index(f):
    rows=offsets(f,0)
    d={key(f,o):o for o in rows}
    assert len(rows)==len(d)
    return d

def ids(f):
    return {k:struct.unpack_from('<H',f.data,o+22)[0] for k,o in index(f).items()}

def skill_order(m,stock,first):
    # 0x6ff97c walks by registry number and joins nondecreasing tiers.
    # Preserve the source mod's swaps between native bases and inert helpers.
    # Translate low slots through their stock owner, and keep the high block
    # ordered above all native layers. P2 has a second Aurora base record.
    prior=ids(IsFile((old/'romfs/GameData/Skill.bin').read_bytes()))
    assert prior.keys()==stock.keys()
    with zipfile.ZipFile(source) as z:
        original=ids(IsFile(z.read(title+'/Mods/romfs/GameData/Skill.bin')))
    assert original.keys()==index(m).keys()
    slots={prior[k]:stock[k] for k in prior}
    alias='SID_神秘の加護'
    split=original[alias]
    high=sorted(set(original.values())-slots.keys())
    assert high[0]>max(slots) and len(high)==len(original)-len(slots)
    slots.update({i:first+j+int(i>split) for j,i in enumerate(high)})
    for k,o in index(m).items():
        struct.pack_into('<H',m.data,o+22,slots[original[k]])
    result=ids(m)
    assert len(set(result.values()))==len(original)
    assert result[alias]+1 not in result.values()
    assert result['SID_[e]FW_zz_exclpad']==max(result.values())<32768
    return result

def rebase(name,m,b):
    # Preserve the game's primary registry numbers and reserve all add-on slots.
    stock=ids(b)
    taken=set(stock.values())
    for layer in ['P0','P1','P2']:
        rel=f'romfs/GameData/{name}_{layer}.bin'
        path=native/rel
        if not path.exists():path=ancestor(rel)
        if path.exists():taken.update(ids(IsFile(path.read_bytes())).values())
    first=max(taken)+1
    if name=='Skill':
        from lyrah import classify
        classify(m)
        result=skill_order(m,stock,first)
        assert set(result.values())&taken==set(stock.values())
        return
    order=index(m)
    assert stock.keys()<=order.keys()
    for k,o in order.items():
        gid=stock.get(k)
        if gid is None:
            gid=first
            first+=1
        struct.pack_into('<H',m.data,o+22,gid)
    check=ids(m)
    assert len(set(check.values()))==len(order)
    assert all(check[k]==v for k,v in stock.items())
    assert all(v not in taken for k,v in check.items() if k not in stock)

def overlay(name,folder):
    filename=name+'_P2.bin'
    p=IsFile((native/'romfs/GameData'/filename).read_bytes())
    m=IsFile((folder/(name+'.bin')).read_bytes())
    b=IsFile((native/'romfs/GameData'/(name+'.bin')).read_bytes())
    fields=sheet(p,0)[1]['fields']
    assert sheet(p,0)[1]==sheet(m,0)[1]==sheet(b,0)[1]
    ref=ids(p)
    dst,custom,base_rows=map(index,(p,m,b))
    copy=Merger(p,m)
    expected={}
    audit=[]
    for k,o in dst.items():
        for j,field in enumerate(fields):
            v=cell(p,o,field)
            result=v
            if k in custom:
                mod=cell(m,custom[k],field)
                old=cell(b,base_rows[k],field) if k in base_rows else None
                if name=='Person' and j==13 and v!=old:
                    result=mod+[s for s in v if s not in old and s not in mod
                                  and not (k in ('PID_アウロラ','PID_ジュラ','PID_スミルノス')
                                           and s=='SID_神位_プレイアブル')]
                    obj=SK.__new__(SK)
                    obj.K=p;obj.F=fields;obj.rows=dst;obj.log=[]
                    obj.strs(k,j,result)
                elif (k not in base_rows or mod!=old) and mod!=v:
                    _,_,size,off=field
                    copy.copy_bytes(custom[k]+off,o+off,size)
                    result=mod
                if v!=mod:
                    audit.append((name,k,j,field[0],str(old),str(v),str(mod),str(result)))
            expected[k,j]=result
    if name=='Skill':
        k='SID_神秘の加護'
        ref[k]=ids(m)[k]+1
        assert ref[k] not in ids(m).values() and len(set(ref.values()))==len(ref)
        struct.pack_into('<H',p.data,dst[k]+22,ref[k])
    data=p.encode()
    test=IsFile(data)
    assert ids(test)==ref
    for k,o in index(test).items():
        for j,field in enumerate(fields):
            assert cell(test,o,field)==expected[k,j],(name,k,j)
    (folder/filename).write_bytes(data)
    return audit
