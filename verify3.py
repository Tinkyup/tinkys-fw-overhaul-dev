import sys,struct,json
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
new=open('out/Auto','rb').read()
print('checksums', core.hashes_match(new), fs.SaveFile('out/Auto').verify() or 'OK')
po=bytearray(open('payload.bin','rb').read()); pn=bytearray(core.unpack(new))
print('size',len(po),'->',len(pn),'delta',len(pn)-len(po))
fo=core.SaveFile(po); fn=core.SaveFile(pn); uo=fo.units(); un=fn.units()
print('units',len(uo),len(un))
bad=0; nums=[]
for a,b in zip(uo,un):
    ga=core.gear(fo,a); gb=core.gear(fn,b)
    ta=core.tail_at(po,a.start,a.end); tb=core.tail_at(pn,b.start,b.end)
    same=(a.person,a.klass,a.flags,a.progress,a.stats,a.masteries,a.items,a.skill_lists,a.counters,a.name,a.look)==(b.person,b.klass,b.flags,b.progress,b.stats,b.masteries,b.items,b.skill_lists,b.counters,b.name,b.look)
    g=(ga.ride,ga.legion) if ga else None; g2=(gb.ride,gb.legion) if gb else None
    na=po[ta-9] if ta>=0 else None; nb=pn[tb-9] if tb>=0 else None; nums.append(nb)
    ids=[c for c,_,_ in b.classes]
    ok=same and g==g2 and na==nb and len(ids)==len(set(ids)) and b.classes[:len(a.classes)]!=None
    # old entries preserved (except zero->254), all playable present
    pres=all(x[0]==y[0] and x[2]==y[2] and (x[1]==y[1] or (x[1]==0 and y[1]==254)) for x,y in zip(a.classes,b.classes))
    # record body after the class list identical apart from pointers: compare tails by content length
    la=a.end-a.start; lb=b.end-b.start
    grow=(len(b.classes)-len(a.classes))*6
    if not(ok and pres and 0<=lb-la-grow<4 or (ok and pres and -4<lb-la-grow<4)): bad+=1; print('PROBLEM',hex(a.start),same,g==g2,na,nb,pres,la,lb,grow)
print('unit problems',bad)
nz=[n for n in nums if n]; print('nonzero handles unique',len(nz)==len(set(nz)),'zero handles',nums.count(0))
# outside pool: every differing u32 word must be an offset shifted by 0..delta
D=len(pn)-len(po)
def chk(a,b,label):
    d=[i for i in range(len(a)) if a[i]!=b[i]]; seen=set(); unexplained=[]
    for i in d:
        if any(i in range(w,w+4) for w in seen): continue
        for w in range(i-3,i+1):
            if w<0 or w+4>len(a): continue
            va=struct.unpack_from('<I',a,w)[0]&0xFFFFFF; vb=struct.unpack_from('<I',b,w)[0]&0xFFFFFF
            if 0<vb-va<=D and va>=0x70000 and a[w+3]==b[w+3]: seen.add(w); break
        else: unexplained.append(i)
    print(label,'changed bytes',len(d),'offset words',len(seen),'unexplained',[hex(x) for x in unexplained[:8]],len(unexplained))
chk(po[:uo[0].start],pn[:un[0].start],'before pool')
chk(po[uo[-1].end:],pn[un[-1].end:],'after pool ')
tr=core.SaveTree.read(pn); print('tree nodes',len(tr.nodes))
sv=fs.SaveFile('out/Auto'); print('second parser units',len(sv.units))
