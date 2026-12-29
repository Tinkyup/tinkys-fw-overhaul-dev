"""Build an offline relocation ledger. Do not emit modules with unresolved edges."""
from sites import *
import bisect,capstone
def read(name):
    with (work/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def edge(w):
    if w&0x7c000000==0x14000000:return 26,0
    if w&0x7e000000==0x36000000:return 14,5
    if w&0x7e000000==0x34000000 or w&0xff000010==0x54000000:return 19,5
def target(w,p):
    bits,shift=edge(w)
    sign=1<<(bits-1)
    return p+4*((((w>>shift)&(sign*2-1))^sign)-sign)
def retarget(w,p,to):
    bits,shift=edge(w)
    v=(to-p)//4
    mask=(1<<bits)-1
    if not -(1<<(bits-1))<=v<(1<<(bits-1)):return None
    word=w&~(mask<<shift)|(v&mask)<<shift
    assert target(word,p)==to
    return word
def main():
    x,y=map(text_segment,(old,native))
    a,b=map(anchors,map(normalize,(x,y)))
    t=np.load(work/'anchors.npz')
    i,j=t['i'],t['j']
    rs=read('records-aligned.csv')
    assert len(rs)==len(list(records()))
    from selector import split
    removed,restore=split(x)
    import json
    growth_words={k-256 for k in json.loads((root/'p1rec/bak_growthmethod/written.json').read_text())}
    shared={0x19791f4:'Confirm',0x196c470:'Right',0x19716a8:'Left'}
    assert len(growth_words)==218 and set(shared)<=growth_words
    assert {p for p in growth_words if x[p//4]}=={0x1964424,0x8ce64c,0x1965078,0x6e26d0,0x19640fc,0x1965990}
    for r in rs:
        p=int(r['Old'],16)
        if p in restore:r['OldReplacement']=restore[p].hex()
    spots={}
    for r in rs:
        if r['Evidence'] in ('anchored','unique','ordered','relocated operand'):
            spots[int(r['Old'],16)]=int(r['Aligned'],16)
    import adapt
    spots.update(adapt.sites(x,y))
    spots.update({0x7ec590:0x7ece5c,0x1a2ec50:0x1a5eae0,0x1a336cc:0x1a6359c,0x763c0c:0x76450c,0x918a60:0x919240})
    from symbols import link
    imports=link(x,y)
    # Resolve changed function entries by independently matched native callers.
    calls=collections.defaultdict(set)
    ix=np.flatnonzero((x&0xfc000000)==0x94000000)
    ends=ix+(((x[ix]&0x03ffffff).astype('int64')^0x02000000)-0x02000000)
    wanted={target(int.from_bytes(w,'little'),p)//4 for n,p,w in records()
            if len(w)==4 and edge(int.from_bytes(w,'little'))}
    for k in ix[np.isin(ends,list(wanted))]:
        k=int(k)
        t=i.searchsorted(k)
        if not 0<t<len(i):continue
        for shift in {j[t-1]-i[t-1],j[t]-i[t]}:
            h=int(k+shift)
            if not np.array_equal(a[k-12:k+13],b[h-12:h+13]):continue
            calls[target(int(x[k]),k*4)].add((k,target(int(y[h]),h*4)))
    def stock(p):
        if p in imports:return imports[p]
        if p in spots:return spots[p]
        if len(calls[p])>=2 and len({v for k,v in calls[p]})==1:return next(iter(calls[p]))[1]
        k=p//4
        t=i.searchsorted(k)
        if not 0<t<len(i):return
        hits=set()
        for idx in (t-1,t):
            lo,hi=sorted([k,i[idx]])
            d=j[idx]-i[idx]
            if hi-lo<4096 and lo+d>=10 and np.array_equal(a[lo-10:hi+11],b[lo+d-10:hi+d+11]):
                hits.add(int(p+4*d))
        if len(hits)==1:return hits.pop()
        # A changed function can still have an unchanged basic block. Require
        # unique local register and opcode context on both sides.
        if k<16 or k+17>=len(a):return
        l,h=i[t-1],i[t]
        v,w=j[t-1],j[t]
        if not 0<w-v<16384 or h-l>16384:return
        for r in (12,8):
            pat=a[k-r:k+r+1].tobytes()
            if a[l-r:h+r+1].tobytes().count(pat)!=1:continue
            buf=b[v-r:w+r+1].tobytes()
            if buf.count(pat)!=1:continue
            offset=buf.index(pat)
            if not offset%4:return int(v*4+offset)
    for r in rs:
        p=int(r['Old'],16)
        if r['Evidence'] in ('unresolved','review') and p//4<len(x) and x[p//4]:
            q=stock(p)
            if q and x[p//4]==y[q//4] and q not in spots.values():spots[p]=q
    # Reserve the prototype and the complete standalone skill pass.
    growth=next((work/'growth').glob('*.disabled')).read_bytes()
    reserved={struct.unpack_from('>I',growth,k)[0]-256 for k in range(5,len(growth)-4,10)}
    skills={int(r['Address'],16):int(r['Replacement'],16) for r in read('native-skills.csv') if r['Replacement']!='-'}
    reserved.update(skills)
    alloc={}
    holes=collections.defaultdict(list)
    for l,h in np.flatnonzero(np.diff((y==0).astype(int),prepend=0,append=0)).reshape(-1,2):
        prev=int(y[l-1])
        if prev in (0xd65f03c0,0xd65f0fff) or prev&0xfc000000==0x14000000 or prev&0xfffffc1f==0xd61f0000:
            if not any(4*z in reserved for z in range(l,h)):
                holes[int(h-l)].append(int(l*4))
    code={int(r['Old'],16) for r in rs if r['Evidence']=='injection' and '/exefs/' in r['Path']}
    code-=removed
    code-=growth_words-set(shared)
    runs=[]
    for p in sorted(code):
        if p-4 in code:continue
        size=1
        while p+4*size in code:size+=1
        runs.append((size,p))
    for size,p in sorted(runs,reverse=True):
        choices=[]
        for n in range(size,8):
            pool=holes[n]
            if not pool:continue
            pos=bisect.bisect_left(pool,p)
            for idx in {max(pos-1,0),min(pos,len(pool)-1)}:
                choices.append((abs(p-pool[idx]),n,idx))
        _,n,idx=min(choices)
        q=holes[n].pop(idx)
        for off in range(0,4*size,4):
            assert not y[(q+off)//4] and q+off not in reserved
            alloc[p+off]=q+off
            reserved.add(q+off)
    assert set(alloc)==code
    elite={p-256 for p in json.loads((root/'p1rec/bak_elite/written.json').read_text())}
    raw={p:d for n,p,d in records() if '/exefs/' in n}
    raw.update(restore)
    obsolete=adapt.redundant_growth(raw,y,target,edge)
    payload={}
    for link,count in [(20,116),(24,94)]:
        starts={p for p in elite if p-4 not in elite and p+24 in elite}
        chain={}
        for p in starts:
            nxt=p+int.from_bytes(raw[p+link],'little')
            if nxt!=p and nxt in starts:chain[p]=nxt
        start,=chain.keys()-set(chain.values())
        seq=[start]
        while seq[-1] in chain:
            seq.append(chain[seq[-1]])
            assert len(seq)<=count
        assert len(seq)==count and raw[seq[-1]+link]==bytes(4)
        for idx,(p,q) in enumerate(zip(seq,sorted(alloc[p] for p in seq))):
            for off in range(0,28,4):
                alloc[p+off]=q+off
                payload[p+off]=int.from_bytes(raw[p+off],'little')
        for p,h in chain.items():
            payload[p+link]=alloc[h]-alloc[p]
            assert 0<payload[p+link]<2**31
    assert len(set(alloc.values()))==len(code)
    voice=set(k-256 for k in json.loads((root/'p1rec/bak_linkvoice/written.json').read_text()))
    for size,p in runs:
        buf=b''.join(raw[p+4*k] for k in range(size))
        if p in voice and size==7 and buf[0]%2==0 and 0<buf[0]<=44 and not any(buf[1+buf[0]//2:]):
            buf=buf[1:]
        try:s=buf.rstrip(b'\0').decode()
        except UnicodeError:continue
        if len(s)>=4 and s.isprintable() and buf.endswith(b'\0'):
            for h in range(p,p+4*size,4):payload[h]=int.from_bytes(raw[h],'little')
    assert raw[0x83ff04]==b'Cla\0'
    payload[0x83ff04]=int.from_bytes(raw[0x83ff04],'little')
    print(len(payload),'identified data words')
    fixes=adapt.operands({p:int.from_bytes(w,'little') for p,w in raw.items()},alloc,x,y)
    import runpy
    checks={name:alloc[p+4] for p,name in shared.items()}
    assert all(alloc[p]+4==alloc[p+4] for p in shared)
    cwd=os.getcwd()
    try:
        composed=runpy.run_path(str(root/'native12/growth.py'),init_globals={'shared':checks,'occupied':reserved})
    finally:os.chdir(cwd)
    assert not ((set(composed['words'])&set(alloc.values()))-{alloc[p] for p in shared})
    reserved=set(alloc.values())|set(skills)|set(composed['words'])
    md=capstone.Cs(capstone.CS_ARCH_ARM64,0)
    import pages
    adjusted=pages.relocate(x,y,a,b,i,j,alloc,spots,restore)
    extra=[]
    vt=composed['table']
    vtable={0x2153918:vt+39*8,0x2153920:vt+40*8}
    adjusted.update(fixes)
    costsites,costwords=adapt.cost(rs,y,alloc,retarget)
    import outfits
    replaced=outfits.replaced()
    result=[]
    modules=collections.defaultdict(dict)
    issues=collections.defaultdict(collections.Counter)
    retired_masks={int(r['Old'],16):int(r['Replacement'],16) for r in read('skill-limit-aligned.csv') if not r['Aligned']}
    for r in rs:
        path=r['Path']
        p=int(r['Old'],16)
        data=bytes.fromhex(r['OldReplacement'])
        w=int.from_bytes(data,'little')
        q=alloc.get(p,spots.get(p))
        status='candidate'
        to=dest=None
        if '/exefs/' not in path:status='non-runtime copy'
        elif p in vtable:
            q=vtable[p]
            assert len(data)==8 and w in alloc
            w=alloc[w]
            modules[path][q+4]=0
            extra.append((path,hex(q+4),'0x0','vtable'))
        elif p==0x188f37c:status='native blessing list'
        elif p==0x1ae93d2:
            name='禁止_汚染'.encode()
            ro=(root/'deliver195/patch12/seg11').read_bytes()
            assert ro.count(name)==1 and data==b'-'
            q=0x1a76000+ro.index(name)+len('禁止'.encode())
        elif p in obsolete:status='native shared growth loop'
        elif p in costsites:status='native blessing cost'
        elif p in growth_words:status='shared growth'
        elif p in replaced:status='native outfit hooks'
        elif p in removed:status='inherit native selector'
        elif p in retired_masks and w==retired_masks[p]:status='native mask scan'
        elif q is None:status='site'
        elif len(data)!=4:
            status='block'
            assert len(data)%4==0
            assert np.array_equal(x[p//4:(p+len(data))//4],y[q//4:(q+len(data))//4])
            block={}
            for off in range(0,len(data),4):
                op=int.from_bytes(data[off:off+4],'little')
                if edge(op):
                    oldtarget=target(op,p+off)
                    newtarget=stock(oldtarget)
                    if newtarget is None:break
                    op=retarget(op,q+off,newtarget)
                    if op is None:break
                block[q+off]=op
            else:
                w=block.pop(q)
                status='candidate'
                for addr,op in block.items():
                    assert addr not in modules[path]
                    modules[path][addr]=op
                    extra.append((path,hex(addr),hex(op),'block'))
        elif q in skills and w==skills[q]:status='skill pass'
        elif q in skills and p not in (0x76d850,0x76d88c,0x76da90,0x76dacc,0x76ddb0,0x76ddec,0x76e060,0x76e09c):
            status='compose skill hook'
        elif q in reserved and p not in alloc and q not in skills:status='compose growth hook'
        elif p in payload:w=payload[p]
        elif p in adjusted:w=adjusted[p]
        elif edge(w):
            to=target(w,p)
            dest=alloc.get(to) if to in alloc else stock(to)
            if dest is None:status='target'
            else:
                w=retarget(w,q,dest)
                if w is None:
                    # Use an unconditional relay for out-of-range conditional branches.
                    slot=min(holes[1],key=lambda v:abs(v-q))
                    relay=retarget(0x14000000,slot,dest)
                    w=retarget(int.from_bytes(data,'little'),q,slot)
                    if relay is None or w is None:status='range'
                    else:
                        holes[1].remove(slot)
                        modules[path][slot]=relay
                        extra.append((path,hex(slot),hex(relay),'relay'))
        elif w&0x1f000000==0x10000000 or w&0x3b000000==0x18000000:status='data reference'
        elif p in alloc and (w<65536 or not list(md.disasm(data,p))):status='payload'
        elif r['Evidence']=='relocated operand' and not edge(int(x[p//4])):status='operand'
        if status=='candidate':
            assert q not in modules[path]
            modules[path][q]=w
        elif status not in ('native outfit hooks','skill pass','native mask scan','inherit native selector','shared growth','native blessing cost','native blessing list','native shared growth loop'):issues[path][status]+=1
        result.append((path,hex(p),hex(q) if q is not None else '',status,hex(to) if to is not None else '',hex(dest) if dest is not None else '',hex(w) if status=='candidate' else ''))
    mainpath=next(path for path in modules if path.startswith('Mods/'))
    for addr,w in costwords.items():
        assert addr not in modules[mainpath]
        modules[mainpath][addr]=w
        extra.append((mainpath,hex(addr),hex(w),'native blessing cost'))
    mainwords=modules[mainpath]
    for purpose,more in [('native skills',skills),('shared growth',composed['words']),
                         ('outfits',outfits.build_hooks(composed,reserved|set(mainwords)))]:
        overlap=mainwords.keys()&more.keys()
        assert len(overlap)==(8 if purpose=='native skills' else 0),(purpose,len(overlap))
        for addr in more.keys()-overlap:
            mainwords[addr]=more[addr]
            extra.append((mainpath,hex(addr),hex(more[addr]),purpose))
    import gods
    for addr,w in gods.words(y).items():
        assert addr not in reserved and not any(addr in words for words in modules.values()),hex(addr)
        mainwords[addr]=w
        extra.append((mainpath,hex(addr),hex(w),'gods earn EXP'))
    import lyrah
    lyrah.prioritize(composed,reserved,mainwords,result,extra,mainpath)
    import battle
    battle.particles(composed,reserved,modules,result,extra)
    import jobintro
    jobintro.build(composed,reserved,modules,extra,mainpath)
    import textsize
    textsize.add(composed,reserved,modules,extra,mainpath)
    import skirmish_relevel
    skirmish_relevel.add(composed,reserved,modules,result,extra,mainpath)
    import part3_mix
    part3_mix.add(composed,reserved,modules,extra,mainpath)
    import charm_match
    charm_match.add(composed,reserved,modules,result,extra,mainpath,json.loads((root/'p1rec/bak_armymatch/labels.json').read_text()))
    import elite_encounters
    elite_encounters.add(composed,reserved,modules,extra,mainpath)
    import rewind_match
    rewind_match.add(composed,reserved,modules,result,extra,mainpath,json.loads((root/'p1rec/bak_armymatch/labels.json').read_text()))
    import levelup_quote
    levelup_quote.add(composed,reserved,modules,result,extra,mainpath)
    import mount_capes
    mount_capes.add(composed,reserved,modules,extra,mainpath)
    import patrols
    patrols.add(composed,reserved,modules,extra,mainpath)
    import recruit_gate
    recruit_gate.add(composed,reserved,modules,result,extra,mainpath)
    import link_voice
    link_voice.add(composed,reserved,modules,result,extra,mainpath)
    import protect_full
    protect_full.add(composed,reserved,modules,result,extra,mainpath)
    report('extra-words.csv','Module Address Word Purpose',extra)
    report('relocations.csv','Module Old New State OldTarget NewTarget Word',result)
    out=work/(work/'latest.txt').read_text().strip()/'Candidates'
    out.mkdir(exist_ok=True)
    info=[]
    for path in sorted(set(r['Path'] for r in rs)):
        words=modules[path]
        info.append((path,len(words),sum(issues[path].values()),dict(issues[path])))
        if issues[path]:continue
        blob=b'IPS32'+b''.join(struct.pack('>IH',q+256,1)+bytes([w]) if path.startswith('Blaze Never Banned/') else struct.pack('>IH',q+256,4)+struct.pack('<I',w) for q,w in sorted(words.items()))+b'EEOF'
        (out/(path.split('/')[0]+'.ips.disabled')).write_bytes(blob)
    report('coverage.csv','Module Candidates Held Reasons',info)
    print(len(alloc),'allocated words',len(info),'modules',sum(not r[2] for r in info),'complete candidates')
    print(collections.Counter(r[3] for r in result))
if __name__=='__main__':main()
