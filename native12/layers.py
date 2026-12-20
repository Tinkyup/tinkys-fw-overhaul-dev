"""Audit both possible fallback chains without modifying any game dump."""
from common import *

def candidates(rel):
    if (native/rel).is_file():
        return native/rel,native/rel
    return ancestor(rel),base/rel

def audit():
    rows=[]
    masks=set()
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            rel=r['Path']
            if r['Action']=='new handle mask':masks.add(rel)
            chained,direct=candidates(rel)
            def digest(p):
                return sha(decode(p.read_bytes())) if p.is_file() else '-'
            x=digest(chained)
            y=x if chained==direct else digest(direct)
            if chained==native/rel:
                state='explicit 1.2'
                assert x==r['Native'],rel
            else:
                assert r['Native']==x and x==r['Previous'],rel
                if x=='-':state='no stock file'
                elif x==y:state='same fallback'
                elif y=='-':state='only 131072'
                else:state='different fallbacks'
            rows.append((r['Folder'],rel,state,x,y))
    import braids,battle,star_spear
    additions=braids.extra|battle.extra|star_spear.extra
    assert additions <= {r[1] for r in rows if r[0]=='Mods'}
    with zipfile.ZipFile(source) as z:
        assert sorted(title+'/'+folder+'/'+rel for folder,rel,*_ in rows if rel not in (additions|masks) and not rel.endswith(('Costume_P2.bin','Person_P2.bin','Skill_P2.bin')))==sorted(
            n for n in z.namelist() if '/romfs/' in n and not n.endswith('/'))
    report('layers.csv','Folder Path Evidence ChainedSHA256 DirectSHA256',rows)
    print(native,len(rows),collections.Counter(row[2] for row in rows))
    print([row[:3] for row in rows if row[1].endswith('/Job.bin')])

if __name__=='__main__':
    audit()
