"""Regenerate the skill_limit word list against native code. See p1rec/skill_limit/LICENSE.
This intermediate pass must be composed with Undying Stock and all custom hooks."""
from align import *

def main():
    x,y=map(text_segment,(old,native))
    a,b=map(anchors,map(normalize,(x,y)))
    t=np.load(work/'anchors.npz')
    i,j=t['i'],t['j']
    with (work/'skill-limit-aligned.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==4655
    writes={}
    sources={}
    rules={}
    # Reconstruct opcode classes from the original GPL word list. Keep operand registers.
    kinds=collections.Counter(int(r['Expected'],16)&~1023 for r in rows)
    for r in rows:
        op=int(r['Expected'],16)
        value=int(r['Replacement'],16)
        kind=op&~1023
        if kinds[kind]>1:
            assert (value&1023)==(op&1023)
            assert rules.setdefault(kind,value&~1023)==value&~1023
        if not r['Aligned']:continue
        assert r['Evidence'] in ('anchored','ordered','unique')
        q=int(r['Aligned'],16)//4
        assert y[q]==op and q not in writes
        writes[q]=value
        sources[q]=r['Old']
    # Known non-skill masks include table hashes and item flags. Transfer exclusions
    # only when both opcode rank between bounds and surrounding code agree.
    excluded={}
    original={int(r['Old'],16)//4 for r in rows}
    for p in np.flatnonzero(np.isin(x&0xfffffc00,list(rules))):
        if p in original:continue
        n=i.searchsorted(p,side='right')
        l,u=i[n-1],i[n]
        v,w=j[n-1],j[n]
        h=np.flatnonzero(b[v:w]==a[p])+v
        k=np.flatnonzero(a[l:u]==a[p])+l
        if len(k)==len(h):
            q=h[k.searchsorted(p)]
            if sum(a[p-10:p+11]==b[q-10:q+11])>=15:excluded[q]=hex(int(p*4))
        else:
            for d in [v-l,w-u]:
                if np.array_equal(a[p-8:p+9],b[p+d-8:p+d+9]):
                    excluded[p+d]=hex(int(p*4))
                    break
    assert not writes.keys()&excluded.keys()
    for q in np.flatnonzero(np.isin(y&0xfffffc00,list(rules))):
        if q in writes or q in excluded:continue
        addr=int(q)*4
        if addr in (0x6d7a8c,0x6de630):
            # ldrh from +0x1c, non-skill flags
            excluded[q]='flags'
        elif 0x7ed5ac<=addr<=0x7f7460 and addr not in (0x7eefd8,0x7ef798):
            # Name buckets index by hash. Skill lookups use the array at +0x40.
            assert int(y[q])&~1023 in (0x12002c00,0x92402c00)
            excluded[q]='hash'
        else:
            op=int(y[q])
            writes[q]=rules[op&~1023]|(op&1023)
            sources[q]='native scan'
    report('native-skills.csv','Address Expected Replacement Source',
           [(hex(int(q)*4),hex(int(y[q])),hex(writes[q]) if q in writes else '-',
             sources.get(q,excluded.get(q))) for q in sorted(writes.keys()|excluded.keys())])
    data=b'IPS32'+b''.join(struct.pack('>IH',int(q)*4+256,4)+struct.pack('<I',v)
                           for q,v in sorted(writes.items()))+b'EEOF'
    (work/'skill-limit.ips.disabled').write_bytes(data)
    print(len(writes),'native skill words,',len(excluded),'excluded,',
          list(sources.values()).count('native scan'),'from opcode scan')
if __name__=='__main__':main()
