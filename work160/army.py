import sys,json,struct,os
sys.path.insert(0,'/home/claude/repo/fefw-editor'); import fefw_core as core
from fefw_core import SaveFile
from num import num_at
U=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
nm=lambda x:U.get('%08x'%x.person,{}).get('name') or '%08x'%x.person
SRC='/home/claude/out154/000/Auto'
src=SaveFile(core.unpack(open(SRC,'rb').read()))
S_UNITS=src.units(); SRC_PERS=[u.person for u in S_UNITS]
def squad_at(f,u):
    t=core.tail_at(f.payload,u.start,u.end); return t-9 if t>=0 else None
def gear_rel(u):
    g=core.gear(src,u)
    if g is None: return None
    return g
def process(path,out):
    raw=open(path,'rb').read(); f=SaveFile(core.unpack(raw)); log={}
    before=[nm(u) for u in f.units()]
    keep={}   # person -> (old id bytes, old unit number)
    for u in f.units():
        a=num_at(f.payload,u)
        keep.setdefault(u.person,(bytes(f.payload[u.start+18:u.start+26]), f.payload[a] if a is not None else None))
    # 1) copy every Lv 50 unit (replace in place, or append)
    order=[su for su in S_UNITS if su.person in keep]+[su for su in S_UNITS if su.person not in keep]
    for su in order:
        units=f.units(); idx=next((i for i,u in enumerate(units) if u.person==su.person),None)
        f=SaveFile(core.copy_unit(src,su,f,replace=idx) if idx is not None else core.copy_unit(src,su,f))
        log[nm(su)]='replaced' if idx is not None else 'added'
    # 2) drop battalions this save doesn't have
    known=core.legion_ids(f)
    for su in S_UNITS:
        g=core.gear(src,su)
        if not (g and g.legion and g.legion.id not in known): continue
        nu=next(u for u in f.units() if u.person==su.person); d=nu.start-su.start
        gd=core.Gear(g.unit_number,g.ride_at+d,g.ride_len,g.ride,g.legion_at+d,g.legion_len,g.legion)
        f=SaveFile(core.with_gear(f,nu,gd,g.ride,None)); log[nm(su)]+=' (battalion dropped)'
    # 3) keep this save's record IDs and unit numbers; new units get a free number
    for su in S_UNITS:
        if su.person not in keep: continue
        nu=next(u for u in f.units() if u.person==su.person); a=num_at(f.payload,nu)
        oid,onum=keep[su.person]; f.payload[nu.start+18:nu.start+26]=oid
        if a is not None and onum is not None: f.payload[a]=onum
    used=set(f.payload[num_at(f.payload,u)] for u in f.units() if u.person in keep and num_at(f.payload,u) is not None)
    for su in S_UNITS:
        if su.person in keep: continue
        nu=next(u for u in f.units() if u.person==su.person); a=num_at(f.payload,nu)
        if a is None: continue
        n=f.payload[a]
        if n in used or n==0:
            n=next(i for i in range(1,250) if i not in used); f.payload[a]=n
        used.add(n)
    nums=[f.payload[num_at(f.payload,u)] for u in f.units() if num_at(f.payload,u) is not None]
    assert len(nums)==len(set(nums)), 'duplicate unit numbers'
    extras=[nm(u) for u in f.units() if u.person not in SRC_PERS]
    after=f.units()
    for su in S_UNITS:
        du=next(u for u in after if u.person==su.person)
        assert f.payload[du.start+59]==50 and du.stats==su.stats, nm(su)
    core.SaveTree.read(f.payload)
    open(out,'wb').write(core.pack(raw,f.payload))
    chk=SaveFile(core.unpack(open(out,'rb').read())); assert [u.person for u in chk.units()]==[u.person for u in after]
    return before,list(log.items()),extras,len(after)
if __name__=='__main__':
    import glob
    names=[f'Chapter_Seo_1_{i}' for i in range(1,13)]+[f'Chapter_Seo_2_{i}' for i in range(1,7)]+['Part_Seo_2']+[f'Chapter_Ism_3_{i}' for i in range(1,4)]+['Part_Ism_3']
    os.makedirs('out',exist_ok=True); rep={}
    for n in names:
        b,log,ex,cnt=process('/home/claude/out154/000/'+n,'out/'+n)
        dropped=[x for x,k in log if 'dropped' in k]; added=[x for x,k in log if k.startswith('added')]
        rep[n]=dict(before=len(b),after=cnt,added=added,extras=ex,battalion_dropped=dropped)
        print(n,len(b),'->',cnt,'added',len(added),'extras',ex,'bat dropped',dropped)
    json.dump(rep,open('report.json','w'),ensure_ascii=False,indent=1)
