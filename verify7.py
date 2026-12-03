import sys,struct,json
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
new=open('out/Auto','rb').read()
print('checksums', core.hashes_match(new), fs.SaveFile('out/Auto').verify() or 'OK')
po=bytearray(core.unpack(open('in/Auto','rb').read())); pn=bytearray(core.unpack(new))
fo=core.SaveFile(po); fn=core.SaveFile(pn); uo=fo.units(); un=fn.units()
plan=json.load(open('plan.json'))
print('size',len(po),'->',len(pn),'units',len(uo),len(un))
bad=0; S5=0
for (idx,name,ab,add,arts,new3),a,b in zip(plan,uo,un):
    ga=core.gear(fo,a); gb=core.gear(fn,b); ta=core.tail_at(po,a.start,a.end); tb=core.tail_at(pn,b.start,b.end)
    same=((a.person,a.klass,a.flags,a.progress,a.stats,a.masteries,a.classes,a.counters,a.name,a.look)==(b.person,b.klass,b.flags,b.progress,b.stats,b.masteries,b.classes,b.counters,b.name,b.look)
      and [(i.id,i.extra,i.magic) for i in core.unit_items(fo,a)]==[(i.id,i.extra,i.magic) for i in core.unit_items(fn,b)]
      and ((ga.ride,ga.legion) if ga else None)==((gb.ride,gb.legion) if gb else None)
      and (po[ta-9] if ta>=0 else None)==(pn[tb-9] if tb>=0 else None)
      and po[a.start+56:a.start+68]==pn[b.start+56:b.start+68])
    L=b.skill_lists; A=a.skill_lists
    ok=(list(L[0])==arts and list(L[1])==ab and list(L[3])==new3 and list(L[5])==list(A[5])+add and list(L[2])==list(A[2]) and list(L[4])==list(A[4])
        and len(ab)==5 and len(set(ab))==5 and set(ab)<=set(L[5]) and set(arts)<=set(L[5]) and len(set(arts))==len(arts))
    S5+=len(add)
    if not (same and ok): bad+=1; print('PROBLEM',name,same,ok)
print('unit problems',bad,'| skills added to learned lists',S5)
a=fo.blocks; b=fn.blocks
print('blocks resized',[(x.name,(y.end-y.start)-(x.end-x.start)) for x,y in zip(a,b) if (y.end-y.start)!=(x.end-x.start)])
mo=core.flag_maps(fo); mn=core.flag_maps(fn)
print('flags same',[[(x.hash,x.value) for x in m.flags] for m in mo]==[[(x.hash,x.value) for x in m.flags] for m in mn])
tr=core.SaveTree.read(pn); print('tree nodes',len(core.SaveTree.read(po).nodes),len(tr.nodes)); print('second parser units',len(fs.SaveFile('out/Auto').units))
