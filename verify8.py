import sys,struct,json
sys.path.insert(0,'/home/claude/repo/fefw-editor'); sys.path.insert(0,'/home/claude')
import fefw_core as core, fefw_save as fs
from wtype import iname
new=open('out/Auto','rb').read()
print('checksums', core.hashes_match(new), fs.SaveFile('out/Auto').verify() or 'OK')
po=bytearray(core.unpack(open('in/Auto','rb').read())); pn=bytearray(core.unpack(new))
fo=core.SaveFile(po); fn=core.SaveFile(pn); uo=fo.units(); un=fn.units()
plan=json.load(open('plan.json')); loads=json.load(open('loads.json'))
bad=0
for (idx,name,ab,add,arts,new3),(i2,n2,items,added,dropped),a,b in zip(plan,loads,uo,un):
    assert idx==i2
    ga=core.gear(fo,a); gb=core.gear(fn,b); ta=core.tail_at(po,a.start,a.end); tb=core.tail_at(pn,b.start,b.end)
    same=((a.person,a.klass,a.flags,a.progress,a.stats,a.masteries,a.classes,a.counters,a.name,a.look)==(b.person,b.klass,b.flags,b.progress,b.stats,b.masteries,b.classes,b.counters,b.name,b.look)
      and ((ga.ride,ga.legion) if ga else None)==((gb.ride,gb.legion) if gb else None)
      and (po[ta-9] if ta>=0 else None)==(pn[tb-9] if tb>=0 else None) and po[a.start+56:a.start+68]==pn[b.start+56:b.start+68])
    L=b.skill_lists; A=a.skill_lists
    ok=(list(L[0])==arts and list(L[1])==ab and list(L[3])==new3 and list(L[5])==list(A[5])+add and len(ab)==5 and set(ab)<=set(L[5]) and set(arts)<=set(L[5]))
    io=core.unit_items(fo,a); inn=core.unit_items(fn,b)
    N=[(i.id,i.extra.hex()) for i in inn if not i.magic]
    iok=([(i.id,i.extra,True) for i in io if i.magic]==[(i.id,i.extra,True) for i in inn if i.magic] and N==[tuple(t) for t in items] and len(N)<=6)
    # nothing lost except listed drops
    lost=sorted(iname(i.id) for i in io if not i.magic and i.id not in [n for n,_ in N])
    if not(same and ok and iok and lost==sorted(set(dropped))): bad+=1; print('PROBLEM',name,same,ok,iok,lost,dropped)
print('unit problems',bad,'| items added',sum(len(l[3]) for l in loads),'| items dropped',[(l[1],l[4]) for l in loads if l[4]])
a=fo.blocks; b=fn.blocks
print('blocks resized',[(x.name,(y.end-y.start)-(x.end-x.start)) for x,y in zip(a,b) if (y.end-y.start)!=(x.end-x.start)])
print('tree',len(core.SaveTree.read(po).nodes),len(core.SaveTree.read(pn).nodes))
J=json.load(open('/home/claude/repo/fefw-editor/job_ids.json',encoding='utf8'))
for (i2,n2,items,added,dropped),b in zip(loads,un):
    print('%-11s %-13s'%(n2,J['%08x'%b.klass]['en']),' / '.join(iname(h)+('[E]' if e else '') for h,e in items))
