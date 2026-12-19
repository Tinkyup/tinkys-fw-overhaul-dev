"""Resolve ADRP + low offsets by paired occurrences in matching native code."""
from sites import *
def page(pc,w):
    val=((w>>29)&3)|(((w>>5)&0x7ffff)<<2)
    return (pc&~4095)+(((val^0x100000)-0x100000)<<12)
def scale(w):
    if w&0xffc00000==0x91000000:return 1
    if w&0x3b000000==0x39000000 and not w&0x04000000:return 1<<(w>>30)
def pair(pc,w,v):
    if w&0x9f000000!=0x90000000 or (v>>5)&31!=w&31 or not scale(v):return
    return page(pc,w)+((v>>10)&4095)*scale(v)
def convert(pc,w,v,addr):
    delta=((addr>>12)-(pc>>12))
    assert -0x100000<=delta<0x100000
    if addr%scale(v):return
    w=(w&0x9f00001f)|((delta&3)<<29)|(((delta>>2)&0x7ffff)<<5)
    v=(v&0xffc003ff)|(((addr&4095)//scale(v))<<10)
    assert pair(pc,w,v)==addr
    return w,v

def references(x,y,a,b,i,j,requested):
    links=collections.defaultdict(set)
    votes=collections.defaultdict(collections.Counter)
    # Native ADRP and its consumer must agree in register use and surrounding instructions.
    at=np.flatnonzero((x&0x9f000000)==0x90000000)
    mask=(x[at]>>29)&3|(((x[at]>>5)&0x7ffff)<<2)
    pages=(at*4>>12)+(mask.astype('int64')^0x100000)-0x100000
    at=at[np.isin(pages,list({k>>12 for k in requested}))]
    for p in at:
        p=int(p)
        t=i.searchsorted(p)
        if not 0<t<len(i):continue
        for k in range(1,8):
            oldaddr=pair(p*4,int(x[p]),int(x[p+k]))
            if oldaddr not in requested:continue
            for shift in {j[t-1]-i[t-1],j[t]-i[t]}:
                q=int(p+shift)
                if not 10<=q<len(y)-18:continue
                if not np.array_equal(a[p-10:p+k+11],b[q-10:q+k+11]):continue
                addr=pair(4*q,int(y[q]),int(y[q+k]))
                if addr is not None:
                    links[oldaddr].add(addr)
                    votes[oldaddr][(addr,k)]+=1
    for addr,opts in links.items():
        direct={q for (q,k),c in votes[addr].items() if k==1}
        if len(direct)==1 and votes[addr][(next(iter(direct)),1)]>=8:
            links[addr]=direct
    # Distinguish SID_ブレイズ可能 from the adjacent SID_ブレイズ中.
    assert 0x225987c in links[0x221987c]
    links[0x221987c]={0x225987c}
    # Native strings can move independently from the matching code.
    for idx,folder in enumerate([old,native]):
        raw=(folder/'exefs/main').read_bytes()
        ro=(root/f'deliver195/patch12/seg{idx}1').read_bytes()
        assert hashlib.sha256(ro).digest()==raw[192:224]
        start=struct.unpack_from('<I',raw,0x24)[0]
        if idx==0:prev,baseaddr=ro,start
    for ptr in requested:
        off=ptr-baseaddr
        if not 0<=off<len(prev):continue
        end=prev.find(b'\0',off,off+512)
        if end-off<6:continue
        text=prev[off:end+1]
        if ro.count(text)==1:links[ptr].add(start+ro.index(text))
    # The mod stores its globals in the unused tail of the MOD0 BSS page.
    for folder,limit in [(old,0x22b3d08),(native,0x22f4d08)]:
        raw=(folder/'exefs/main').read_bytes()
        mo=int((x if folder==old else y)[1])
        off=mo-struct.unpack_from('<I',raw,0x24)[0]
        segment=(root/('deliver195/patch12/seg01' if folder==old else 'deliver195/patch12/seg11')).read_bytes()
        assert segment[off:off+4]==b'MOD0' and mo+struct.unpack_from('<I',segment,off+12)[0]==limit
    for addr in requested:
        if 0x22b3d10<=addr<0x22b4000:links[addr]={addr+0x41000}
    # Multiple code references may share a page. Require identical displacement
    # at the independently mapped symbols immediately bracketing the candidate.
    sole=sorted(k for k in links if len(links[k])==1)
    for key,options in links.items():
        if len(options)<2:continue
        low=max((k for k in sole if key-512<=k<key),default=None)
        high=min((k for k in sole if key<k<=key+512),default=None)
        if low and high:
            prev=next(iter(links[low]))-low
            after=next(iter(links[high]))-high
            if prev==after and key+prev in options:links[key]={key+prev}
    data12=(root/'deliver195/patch12/seg12').read_bytes()
    offset=data12.index(struct.pack('<Q',0x1a63570))-0xc8
    assert struct.unpack_from('<Q',data12,offset+0x270)[0]==0x1a63840
    links.update({0x2168ce0:{0x1fcc000+offset},0x2219d98:{0x2259db0},
                  0x719ee0:{0x71a160},0x8f3a14:{0x8f3c54},0x6dd9cc:{0x6dda0c}})
    report('pages.csv','Previous Candidates',[(hex(k),' '.join(map(hex,sorted(links[k])))) for k in sorted(requested)])
    return {k:next(iter(v)) for k,v in links.items() if len(v)==1}

def relocate(x,y,a,b,i,j,alloc,spots,restore):
    from relocate import target
    data={p:int.from_bytes(d,'little') for n,p,d in records() if len(d)==4 and '/exefs/' in n}
    data.update({p:int.from_bytes(d,'little') for p,d in restore.items()})
    pairs={}
    for p,w in data.items():
        if w&0x9f000000!=0x90000000:continue
        h=p+4
        if data.get(h,0)&0xfc000000==0x14000000:h=target(data[h],h)
        if page(p,w)==0x22b3000:
            for _ in range(5):
                if h not in data or pair(p,w,data[h]) is not None:break
                if data[h]&0xfc000000==0x14000000:h=target(data[h],h)
                elif data[h]&31==w&31:break
                else:h+=4
        if h not in data:continue
        addr=pair(p,w,data[h])
        if addr is not None:pairs[p]=(h,addr)
    links=references(x,y,a,b,i,j,{v for h,v in pairs.values()})
    converted={}
    for p,(h,addr) in pairs.items():
        q=alloc.get(p,spots.get(p))
        if q is None or h not in alloc and h not in spots:continue
        dest=links.get(addr)
        if addr&~3 in alloc:dest=alloc[addr&~3]+(addr&3)
        if dest is None:continue
        result=convert(q,data[p],data[h],dest)
        if result:
            for loc,op in zip([p,h],result):
                assert converted.setdefault(loc,op)==op
    print(len(pairs),'address pairs',len(converted),'words rebased')
    return converted
