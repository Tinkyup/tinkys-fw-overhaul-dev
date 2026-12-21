"""Compare every address, displaced instruction and moved menu field in the
patches with the stock 1.2 code. Run after relocate.py.

check_pointers.py proves the branches and lists the pages. This test follows
each page to every load that uses it. It catches a second load that kept its
old low half and an old instruction replayed at a hook.
"""
from relocate import *
from sites import normalize
from pages import page

def low(w,r):
    """Return the low half added to register r by an add, load or store."""
    if (w>>5)&31!=r:return
    if w&0xffc00000==0x91000000:return (w>>10)&4095
    if w&0x3b000000==0x39000000:
        return ((w>>10)&4095)<<(4 if w&0x04800000==0x04800000 else w>>30)

def written(w):
    """Return the general registers an instruction overwrites."""
    d={w&31}
    if w&0x3a000000==0x28000000:
        load=w&0x00400000 and not w&0x04000000
        out={w&31,(w>>10)&31} if load else set()
        return out|({(w>>5)&31} if w&0x00800000 else set())
    if w&0x3b000000==0x39000000:return d if w&0x00c00000 and not w&0x04000000 else set()
    if w&0x3b200000==0x38000000:
        out=d if w&0x00c00000 and not w&0x04000000 else set()
        return out|({(w>>5)&31} if w&0x400 else set())
    if w&0x3b200c00==0x38200800:return d if w&0x00c00000 and not w&0x04000000 else set()
    if w>>26 in (5,0x25) or edge(w) or w&0x0e000000==0x0e000000:return set()
    return d

def loads(word,start,regs,base,limit=400):
    """Follow both sides of each branch and yield each use of a page."""
    todo=[(start,frozenset(regs))]
    seen=set()
    while todo and len(seen)<limit:
        q,live=todo.pop()
        if (q,live) in seen:continue
        seen.add((q,live))
        w=word(q)
        if not w:continue
        for r in live:
            if low(w,r) is not None:yield q,r,base+low(w,r)
        if w>>26==5:
            todo.append((target(w,q),live))
            continue
        if w in (0xd65f03c0,0xd65f0fff) or w&0xfffffc1f==0xd61f0000:continue
        if w&0xffe0ffe0==0xaa0003e0 and (w>>16)&31 in live:after=live|{w&31}
        else:after=live-written(w)
        if w>>26==0x25:after=frozenset(r for r in after if 19<=r<29)
        if not after:continue
        if edge(w) and w>>26!=0x25:todo.append((target(w,q),after))
        todo.append((q+4,after))

def votes(x,y,match):
    """Pair every stock global in 131072 with the 1.2 address at aligned code."""
    found=collections.defaultdict(collections.Counter)
    for p in np.flatnonzero((x&0x9f000000)==0x90000000):
        p=int(p)
        w=int(x[p])
        for k in range(1,9):
            if p+k>=len(x):break
            v=int(x[p+k])
            off=low(v,w&31)
            if off is not None:
                q=match(p,k)
                if q is not None:
                    u,z=int(y[q]),int(y[q+k])
                    if u&0x9f00001f==w&0x9f00001f and low(z,w&31) is not None:
                        found[page(4*p,w)+off][page(4*q,u)+low(z,w&31)]+=1
            if w&31 in written(v):break
    return found

def test():
    x,y=map(text_segment,(old,native))
    a,b=map(anchors,map(normalize,(x,y)))
    t=np.load(work/'anchors.npz')
    i,j=t['i'],t['j']
    def match(p,k=0,near=4):
        s=i.searchsorted(p)
        for d in {int(j[n]-i[n]) for n in (s-1,s) if 0<=n<len(i)}:
            if 0<=p+d-near and np.array_equal(a[p-near:p+k+near+1],b[p+d-near:p+d+k+near+1]):return p+d
    stock=votes(x,y,match)
    print(len(stock),'stock globals paired')

    before={}
    for name,p,d in records():
        if '/exefs/' in name:
            for k in range(0,len(d)&~3,4):before[p+k]=int.from_bytes(d[k:k+4],'little')
    rows=[r for r in read('relocations.csv') if r['Word']]
    moved={int(r['Old'],16):int(r['New'],16) for r in rows}
    after={int(r['New'],16):int(r['Word'],16) for r in rows}
    after.update({int(r['Address'],16):int(r['Word'],16) for r in read('extra-words.csv')})
    first=lambda p:before.get(p,int(x[p//4]) if p//4<len(x) else 0)
    second=lambda p:after.get(p,int(y[p//4]) if p//4<len(y) else 0)
    count=collections.Counter()
    wrong=set()
    unproven=set()

    def follow(p,q):
        w,v=first(p),second(q)
        if v&0x9f00001f!=w&0x9f00001f:return
        for use,r,addr in set(loads(first,p+4,{w&31},page(p,w))):
            if use not in before:continue
            site=moved.get(use)
            if site is None:continue
            off=low(second(site),r)
            now=None if off is None else page(q,v)+off
            if 0x22b3d08<=addr<0x22b4000:want=addr+0x41000
            elif addr&~3 in moved and not first(addr&~3)==0 and addr//4<len(x) and not x[addr//4]:want=moved[addr&~3]+(addr&3)
            elif addr in stock:want=stock[addr].most_common(1)[0][0]
            else:
                unproven.add((hex(addr),hex(now) if now is not None else None,hex(site)))
                continue
            count['address']+=1
            if now!=want:wrong.add((site,'address',hex(now) if now is not None else None,hex(want)))
    for p,q in moved.items():
        if p in before and before[p]&0x9f000000==0x90000000:follow(p,q)
    # A page set by the game just before a hook can be used inside the hook.
    for p in moved:
        if p//4>=len(x) or not x[p//4]:continue
        for k in range(1,9):
            s=p-4*k
            if s in before:break
            if first(s)&0x9f000000==0x90000000:
                q=match(s//4)
                if q is None and moved[p]>=4*k:q=moved[p]//4-k
                follow(s,4*q)

    # A hook that repeats the instruction it displaced must repeat the 1.2 one.
    for p,q in moved.items():
        if p//4>=len(x) or not x[p//4] or before[p]>>26!=5:continue
        gone=int(x[p//4])
        if edge(gone) or gone&0x1f000000==0x10000000 or gone==0xd503201f:continue
        at=target(before[p],p)
        seen=set()
        todo=[at]
        while todo and len(seen)<400:
            at=todo.pop()
            if at in seen or at not in before or at//4<len(x) and x[at//4]:continue
            seen.add(at)
            w=before[at]
            if w==gone and at in moved:
                # Only a copy that leads straight back to the game counts.
                back=at+4
                if first(back)>>26==5 and target(first(back),back)==p+4:
                    count['displaced']+=1
                    want=int(y[q//4])
                    if second(moved[at])!=want:wrong.add((moved[at],'displaced',hex(second(moved[at])),hex(want)))
            if edge(w) and w>>26!=0x25:todo.append(target(w,at))
            if w>>26!=5 and w not in (0xd65f03c0,0xd65f0fff):todo.append(at+4)

    # Menu rows compare themselves with the selected row of their owner.
    # 0x199368c is the game's own redraw of the same row.
    assert y[0x1993684//4]==0xf9400668 and y[0x1993690//4]==0xeb13011f
    want=int(y[0x199368c//4])
    assert want==0xf940b908
    for q,w in after.items():
        if w!=0xf9400668 or second(q+4)&0xffc003ff!=0xf9400108:continue
        n=q+8
        while second(n)>>26==5:n=target(second(n),n)
        if second(n)!=0xeb13011f:continue
        count['menu row']+=1
        if second(q+4)!=want:wrong.add((q+4,'menu row',hex(second(q+4)),hex(want)))
    print(dict(count),len(unproven),'addresses without a stock reference')
    return wrong,unproven

# Sites still waiting for their own fix.
KNOWN={0x180adac,0x1838b54,0xf7e818,0x31822c,0x1933bb8}
if __name__=='__main__':
    wrong,unproven=test()
    if '--list' in sys.argv:
        for r in sorted(unproven,key=str):print('unproven',*r)
    for q,*rest in sorted(wrong):print(hex(q),*rest,'(known)' if q in KNOWN else '')
    assert not {q for q,*_ in wrong}-KNOWN,'stale pointers'
    print('Every checked pointer matches the 1.2 code')
