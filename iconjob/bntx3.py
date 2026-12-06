import struct,sys
sys.path.insert(0,'/home/claude')
import resdic
from bntxmerge import textures, resarc
def str_order(x):
    st=struct.unpack_from('<H',x,0x16)[0]; cnt=struct.unpack_from('<I',x,st+0x10)[0]
    p=st+0x14; out=[]
    for i in range(cnt+1):
        ln=struct.unpack_from('<H',x,p)[0]; out.append(bytes(x[p+2:p+2+ln])); p+=2+ln+1; p+=p%2
    return out
def build(texs, template, order=None, nodes=None):
    """Same layout as the game's file: STR order ['', file name, names...], BRTD data padded to 0x1000."""
    N=len(texs)
    out=bytearray(template[:0x198]); out+=bytes(8*N)
    str_at=len(out)
    fname=b'__Combined'
    tnames=[t.name for t in texs]
    if order and fname in order:   # keep the file's own string order (Icon_Job puts __Combined elsewhere)
        seq=[nm for nm in order if nm in set(tnames) or nm in (b'',fname)]
        # new names go right after the name they were copied next to (caller passes them in order list) or at the end
        seq+= [nm for nm in tnames if nm not in set(seq)]
    else:
        seq=[b'',fname]+[nm for nm in (order or []) if nm in set(tnames) and nm not in (b'',fname)]
        seq+= [nm for nm in tnames if nm not in set(seq)]
    blob=bytearray(); spos={}
    for nm in seq:
        spos.setdefault(nm,str_at+0x14+len(blob)+2)
        blob+=struct.pack('<H',len(nm))+nm+b'\0'
        if len(blob)%2: blob+=b'\0'
    body=struct.pack('<I',len(seq)-1)+bytes(blob)
    dict_at=str_at+0x10+len(body); pad=(-dict_at)%8; body+=bytes(pad); dict_at+=pad
    nodes=nodes if nodes is not None else resdic.build(tnames)
    dic=b'_DIC'+struct.pack('<I',N)
    for ref,l,r,key in nodes: dic+=struct.pack('<iHHQ',ref,l,r,spos[key]-2)
    body+=dic
    brti_at=str_at+0x10+len(body); assert brti_at%8==0
    out+=b'_STR'+struct.pack('<III',len(body)+0x10,len(body)+0x10,0)+body
    assert len(out)==brti_at
    end_brti=brti_at+0x2a8*N
    brtd_hdr=((end_brti+0x10+0xfff)//0x1000)*0x1000-0x10
    data=bytearray(); dpos=[]
    for t in texs:
        a=max(t.align,1); p=len(data); p+=(-p)%a
        data+=bytes(p-len(data)); dpos.append(brtd_hdr+0x10+p); data+=t.data
    data+=bytes((-(brtd_hdr+0x10+len(data)))%0x1000)      # memory pool: block ends on a 4 KB boundary
    brtis=bytearray()
    for i,t in enumerate(texs):
        b=bytearray(t.brti); at=brti_at+0x2a8*i
        nxt=0x2a8 if i<N-1 else brtd_hdr-at
        struct.pack_into('<III',b,4,nxt,nxt,0)
        struct.pack_into('<Q',b,0x60,spos[t.name]-2)
        struct.pack_into('<Q',b,0x68,0x20)
        struct.pack_into('<Q',b,0x70,at+0x2a0)
        struct.pack_into('<Q',b,0x80,at+0xa0)
        struct.pack_into('<Q',b,0x88,at+0x1a0)
        for k,r in enumerate(t.rel): struct.pack_into('<Q',b,0x2a0+8*k,dpos[i]+r)
        brtis+=b
    out+=brtis
    out+=bytes(brtd_hdr-len(out))
    out+=b'BRTD'+struct.pack('<III',0,0x10+len(data),0)+data
    rlt_at=len(out)
    struct.pack_into('<I',out,0x24,N)
    struct.pack_into('<Q',out,0x28,0x198)
    struct.pack_into('<Q',out,0x30,brtd_hdr)
    struct.pack_into('<Q',out,0x38,dict_at)
    struct.pack_into('<Q',out,0x40,0x58)
    for i in range(N): struct.pack_into('<Q',out,0x198+8*i,brti_at+0x2a8*i)
    e1=[(0x28,1,1,0),(0x38,1,2,0)]
    full,rest=divmod(N,255); o=0x198   # full runs of 255 pointers share one entry (repeat count), as the game's files do
    if full: e1.append((o,full,255,0)); o+=8*255*full
    if rest: e1.append((o,1,rest,0))
    e1.append((dict_at+0x10,N+1,1,1))
    e1.append((brti_at+0x60,N,3,0x2a8//8-3))
    e1.append((brti_at+0x80,N,2,0x2a8//8-2))
    e2=[(0x30,1,1,0),(brti_at+0x2a0,N,1,0x2a8//8-1)]
    rlt=b'_RLT'+struct.pack('<III',rlt_at,2,0)
    rlt+=struct.pack('<QIIII',0,0,end_brti,0,len(e1))
    rlt+=struct.pack('<QIIII',0,brtd_hdr,0x10+len(data),len(e1),len(e2))
    for e in e1+e2: rlt+=struct.pack('<IHBB',*e)
    out+=rlt
    struct.pack_into('<I',out,0x10,spos[fname])
    struct.pack_into('<H',out,0x16,str_at)
    struct.pack_into('<I',out,0x18,rlt_at)
    struct.pack_into('<I',out,0x1c,len(out))
    return bytes(out)
