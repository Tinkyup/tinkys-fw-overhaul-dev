"""Merge only the seven Growth_P2 magic edits and seven Reliance_P2 pairs."""
from pathlib import Path
import struct
import sys

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parent), str(here.parent/'gd')]
from dump import key, cell
from isfile import IsFile
from isschema import Schema

gd = here.parent/'out143/04007EF01F8AE000/Mods/romfs/GameData'

def source(name):
    path = gd/(name+'.bin')
    backup = here/(name+'.before_god_magic12.bin')
    if not backup.exists():
        backup.write_bytes(path.read_bytes())
    f = IsFile(backup.read_bytes())
    return path, backup, f, Schema(f)

def magic():
    path, backup, f, s = source('Growth')
    i = s.inst[3]
    assert i['name']=='技能習得' and s.types[i['type']]['rs']==72
    changes = {
        'LID_ジュラ': {(5,3):('ファイアー','ウィンド'), (5,5):('ウィンド','シェイバー'),
                     (5,7):('ボルガノン','ブリザー'), (5,9):('シェイバー','フィンブルの夜')},
        'LID_スミルノス': {(0,0):('アイスブレード','サンダーストーム'),
                       (5,9):('サンダーストーム','アグネアの矢'), (5,11):('エクスカリバー','フィンブルの夜')}
    }
    checked = {}
    for r in range(i['count']):
        a = i['rows']+48*r
        owner = key(f,a)
        if owner not in changes:
            continue
        start = f.target(a+32)[1]
        count = struct.unpack_from('<H',f.data,a+18)[0]
        edits = changes[owner]
        new = []
        found = set()
        for u in range(count):
            b = start+72*u
            lv,typ,rank = f.data[b+32:b+35]
            sid = f.target(b+40)[1]
            if owner=='LID_スミルノス' and (lv,typ,rank)==(0,5,12) and sid in ('SID_フィンブルの夜','SID_アグネアの矢'):
                continue
            if lv==0 and (typ,rank) in edits:
                old,target = edits[typ,rank]
                if sid=='SID_'+old:
                    found.add((typ,rank))
                    sid='SID_'+target
            # Compact only within this list. Keep all condition pointers and row IDs.
            dst = start+72*len(new)
            if dst!=b:
                f.data[dst:dst+72] = f.data[b:b+72]
                for p in range(0,72,8):
                    f.ptr.pop(dst+p,None)
                    if b+p in f.ptr:
                        f.ptr[dst+p]=f.ptr[b+p]
                struct.pack_into('<H',f.data,dst+16,len(new))
            f.set_ptr(dst+40,('s',sid))
            new.append((lv,typ,rank,sid))
        assert found==set(edits) and count-len(new)==(2 if owner=='LID_スミルノス' else 0)
        for _,target in edits.values():
            assert sum(row[-1]=='SID_'+target for row in new)==1
        struct.pack_into('<H',f.data,a+18,len(new))
        for p in range(start+72*len(new),start+72*count,8):
            f.set_ptr(p,None)
        checked[owner]=(start,new)
    assert checked.keys()==changes.keys()
    raw=f.encode()
    test=IsFile(raw)
    for owner,(start,new) in checked.items():
        for j,row in enumerate(new):
            b=start+72*j
            assert (*test.data[b+32:b+35],test.target(b+40)[1])==row
        print(owner,len(new),'learnset rows verified')
    return path,backup,raw

def supports():
    path,backup,f,s=source('Reliance')
    i=s.inst[1]
    t=s.types[i['type']]
    assert i['name']=='特殊支援' and t['rs']==88
    fields=t['fields']
    offsets={name:off for name,_,_,off in fields}
    def read(obj,inst):
        return [tuple(cell(obj,inst['rows']+r*88,q) for q in fields) for r in range(inst['count'])]
    old=read(f,i)
    pairs=[('イシュマール','ジュラ','回避',5),('イシュマール','スミルノス','魔防',1),
           ('イシュマール','アウロラ','物防',1),('セオドラ','アウロラ','必殺',5),
           ('オルヘル','アウロラ','魔攻',1),('セントリオン','アウロラ','命中',5),
           ('ノムヴェデ','スミルノス','命中',5)]
    end=i['rows']+88*len(old)
    highest=max(struct.unpack_from('<H',f.data,a+22)[0] for a in range(i['rows'],end,88))
    gap=88*len(pairs)
    f.insert(end,gap)
    expected=old.copy()
    for j,(left,right,stat,value) in enumerate(pairs):
        ids=('PID_'+left,'PID_'+right)
        assert all(set(ids)!=set(row[:2]) for row in expected)
        a=end+88*j
        struct.pack_into('<4H',f.data,a+16,len(old)+j,1,0,highest+j+1)
        for q,pid in zip(fields,ids):
            f.set_ptr(a+q[3],('s',pid))
        struct.pack_into('<h',f.data,a+offsets[stat],value)
        expected.append(ids+tuple(value if q[0]==stat else 0 for q in fields[2:]))
    struct.pack_into('<H',f.data,i['at']+(gap if i['at']>=end else 0)+18,len(expected))
    raw=f.encode()
    test=IsFile(raw)
    assert read(test,Schema(test).inst[1])==expected
    print(len(old),'existing pairs preserved, seven added')
    return path,backup,raw

if __name__=='__main__':
    results=[magic(),supports()]
    for path,backup,raw in results:
        assert raw!=backup.read_bytes() and path.read_bytes() in (backup.read_bytes(),raw),path
    for path,backup,raw in results:
        if path.read_bytes()!=raw:
            path.write_bytes(raw)
