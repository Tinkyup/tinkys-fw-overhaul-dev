"""Find exact unique normalized ARM64 windows. Never activate provisional patches."""
from common import *
import numpy as np
import ctypes as ct
def text_segment(path):
    b=(path/'exefs/main').read_bytes()
    offset,addr,n=struct.unpack_from('<III',b,16)
    assert addr==0 and b[:4]==b'NSO0'
    if b[12]&1:
        size=struct.unpack_from('<I',b,96)[0]
        dest=ct.create_string_buffer(n)
        if ct.CDLL('liblz4.so.1').LZ4_decompress_safe(b[offset:offset+size],dest,size,n)==n:
            text=dest.raw
        else:
            text=(root/'deliver195/patch12'/('seg00' if path==old else 'seg10')).read_bytes()
    else:
        text=b[offset:offset+n]
    assert hashlib.sha256(text).digest()==b[160:192]
    return np.frombuffer(text,dtype='<u4')
def normalize(t):
    v=t.copy()
    # Preserve instruction, registers, and condition codes.
    for mask,op,keep in [(0x7c000000,0x14000000,0xfc000000),(0x1f000000,0x10000000,0x9f00001f),
                         (0xff000010,0x54000000,0xff00001f),(0x7e000000,0x34000000,0xff00001f),
                         (0x7e000000,0x36000000,0xfff8001f),(0x3b000000,0x18000000,0xff00001f)]:
        v[(t&mask)==op]&=keep
    return v
def records():
    with zipfile.ZipFile(source) as z:
        for name in sorted(z.namelist()):
            if not name.lower().endswith('.ips'):continue
            b=z.read(name)
            assert b[:5]==b'IPS32' and oldid in name
            i=5
            while b[i:i+4]!=b'EEOF':
                off,n=struct.unpack_from('>IH',b,i)
                i+=6
                if n:
                    data=b[i:i+n]
                    i+=n
                else:
                    data=b[i+2:i+3]*int.from_bytes(b[i:i+2],'big')
                    i+=3
                yield name.split('/',1)[1],off-256,data
            assert i+4==len(b)
def windows(v,r):
    n=len(v)-2*r
    out=np.zeros(n,dtype=np.uint64)
    for j in range(2*r+1):
        out*=1000003
        out+=v[j:j+n]
    return out
def unique(v,keys,r):
    h=windows(v,r)
    order=h.argsort()
    sorted_h=h[order]
    a=sorted_h.searchsorted(keys)
    b=sorted_h.searchsorted(keys,side='right')
    return np.where(b==a+1,order[a.clip(max=len(h)-1)]+r,-1)
def locate(a,b,indices):
    matches={}
    for r in (24,10,4):
        ii=np.array([i for i in indices if r<=i<len(a)-r and i not in matches],dtype=int)
        if not len(ii):break
        keys=windows(a,r)[ii-r]
        dest=unique(b,keys,r)
        src=unique(a,keys,r)
        for i,j in zip(ii[(ii==src)&(dest>=0)],dest[(ii==src)&(dest>=0)]):
            if np.array_equal(a[i-r:i+r+1],b[j-r:j+r+1]):
                matches[int(i)]=(int(j),r)
    return matches
def anchors(t):
    # Relocated data references change low page offsets following ADRP.
    v=t.copy()
    pages=np.flatnonzero((t&0x9f000000)==0x90000000)
    pages=pages[pages<len(t)-7]
    for delta in range(1,8):
        at=pages+delta
        op=t[at]
        match=(((op>>5)&31)==(t[pages]&31)) & (((op&0xffc00000)==0x91000000)|((op&0x3b000000)==0x39000000))
        v[at[match]]&=0xffc003ff
    return v
def main():
    x,y=map(text_segment,(old,native))
    a,b=normalize(x),normalize(y)
    rs=list(records())
    skills={}
    import json
    for f in (root/'p1rec/skill_limit').glob('*.json'):
        for d in json.loads(f.read_text()):
            addr=int(d['addr'],0)-0x7100000000
            assert int(x[addr//4])==int(d['old'],0)
            skills[addr]=int(d['new'],0)
    assert len(skills)==4655
    indices=sorted({p//4 for _,p,_ in rs}|{p//4 for p in skills})
    hits=locate(a,b,indices)
    relaxed=locate(anchors(a),anchors(b),[i for i in indices if i not in hits])
    for i,(j,r) in relaxed.items():
        if a[i]==b[j] and r>=10:hits[i]=(j,r)
    rows=[]
    words=[]
    for name,p,d in rs:
        j,r=hits.get(p//4,(-1,0))
        q=j*4+p%4
        state='unmapped'
        before=after=''
        if j>=0:
            before=x.view('u1')[p:p+len(d)].tobytes()
            after=y.view('u1')[q:q+len(d)].tobytes()
            state='different bytes' if before!=after else 'unique context'
            if len(d)>4 or p%4:state='review block'
            elif x[p//4]!=a[p//4] or normalize(np.frombuffer(d,dtype='<u4'))[0]!=int.from_bytes(d,'little'):state='review PC-relative'
            elif p//4 in relaxed:state='page-relative context'
            before,after=before.hex(),after.hex()
        rows.append((name,hex(p),len(d),hex(q) if j>=0 else '',r,state,before,after,d.hex()))
    report('records.csv','Path Old Size Candidate Radius State OldBytes NativeBytes OldReplacement',rows)
    for p,w in sorted(skills.items()):
        j,r=hits.get(p//4,(-1,0))
        ok=j>=0 and x[p//4]==y[j] and r>=10
        words.append((hex(p),hex(j*4) if j>=0 else '',r,hex(int(x[p//4])),hex(int(y[j])) if j>=0 else '',hex(w),'candidate' if ok else 'review'))
    report('skill-limit.csv','Old Candidate Radius Expected Native Replacement State',words)
    print(len(rs),collections.Counter(row[5] for row in rows),collections.Counter(row[-1] for row in words))
if __name__=='__main__':main()
