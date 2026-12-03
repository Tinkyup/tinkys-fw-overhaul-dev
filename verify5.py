import sys,struct,json
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8'))
new=open('out/Auto','rb').read()
print('checksums', core.hashes_match(new), fs.SaveFile('out/Auto').verify() or 'OK')
po=bytearray(core.unpack(open('in/Auto','rb').read())); pn=bytearray(core.unpack(new))
fo=core.SaveFile(po); fn=core.SaveFile(pn); uo=fo.units(); un=fn.units()
print('size',len(po),'->',len(pn),'units',len(uo),'->',len(un))
pool=fn.block('UnitPool'); print('pool count field',struct.unpack_from('<H',pn,pool.start+6)[0])
bad=0
for a,b in zip(uo,un):
    ga=core.gear(fo,a); gb=core.gear(fn,b); ta=core.tail_at(po,a.start,a.end); tb=core.tail_at(pn,b.start,b.end)
    if not ((a.person,a.klass,a.flags,a.progress,a.stats,a.masteries,a.classes,a.items,a.skill_lists,a.counters,a.name,a.look)==(b.person,b.klass,b.flags,b.progress,b.stats,b.masteries,b.classes,b.items,b.skill_lists,b.counters,b.name,b.look)
            and ((ga.ride,ga.legion) if ga else None)==((gb.ride,gb.legion) if gb else None)
            and (po[ta-9] if ta>=0 else None)==(pn[tb-9] if tb>=0 else None) and a.end-a.start==b.end-b.start
            and len(po[a.start:a.end])==len(pn[b.start:b.end])): bad+=1
    # byte compare ignoring 4-byte offset words is covered by field compare + length
print('original units changed:',bad)
for b in un[len(uo):]:
    s=b.start; t=core.tail_at(pn,s,b.end); g=core.gear(fn,b)
    ok=(len(b.classes)==63 and all(v==254 for _,v,_ in b.classes) and b.masteries==[(i,2560) for i in range(13)]
        and pn[t-9]==0 and g.ride is None and g.legion is None and not b.items and not any(b.skill_lists) and pn[s+59]==1)
    print(' %-10s %-12s lv %d hp %d classes %d masteries %d handle %d %s'%(U['%08x'%b.person]['name'],J['%08x'%b.klass]['en'],pn[s+59],struct.unpack_from('<H',pn,s+64)[0],len(b.classes),len(b.masteries),pn[t-9],'OK' if ok else 'PROBLEM'))
ps=[x.person for x in un]; print('no duplicate characters',len(ps)==len(set(ps)))
hs=[pn[core.tail_at(pn,x.start,x.end)-9] for x in un if core.tail_at(pn,x.start,x.end)>=0]; nz=[h for h in hs if h]
print('nonzero handles unique',len(nz)==len(set(nz)),'| zero handles',hs.count(0))
mo=core.flag_maps(fo); mn=core.flag_maps(fn)
for a,b in zip(mo,mn):
    da={x.hash:x.value for x in a.flags}; db={x.hash:x.value for x in b.flags}
    added={k:v for k,v in db.items() if k not in da}; changed=[k for k in da if db.get(k)!=da[k]]
    if added or changed: print('flag map',a.index,'added',len(added),'values',set(added.values()),'changed/removed',len(changed))
print('flag maps',len(mo),len(mn))
tr=core.SaveTree.read(pn); print('tree nodes',len(tr.nodes)); print('second parser ok',len(fs.SaveFile('out/Auto').units)>0)
# blocks other than UnitPool / GameUserData: same size
