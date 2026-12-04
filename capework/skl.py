import zstandard,struct,sys
def load(p): return bytearray(zstandard.ZstdDecompressor().decompress(open(p,'rb').read(),max_output_size=1<<28))
def sstr(d,o):
    n=struct.unpack_from('<H',d,o)[0]; return d[o+2:o+2+n].decode('utf8','replace')
def skeleton(d):
    o=d.find(b'FSKL'); assert o>=0
    arr=struct.unpack_from('<Q',d,o+0x10)[0]
    for cnt_off in (0x38,0x30,0x40,0x48):
        n=struct.unpack_from('<H',d,o+cnt_off)[0]
        if 20<n<400: break
    bs=0x60; names=[sstr(d,struct.unpack_from('<Q',d,arr+bs*i)[0]) for i in range(n)]
    return o,arr,bs,n,names
def bones(d):
    o,arr,bs,n,names=skeleton(d); out=[]
    for i in range(n):
        b=arr+bs*i
        # find index field: u16 == i followed by parent
        for off in range(0x18,0x38,2):
            if struct.unpack_from('<H',d,b+off)[0]==i and (i==0 or True):
                cand=off; break
        out.append((b,names[i]))
    # determine idx offset robustly: offset where value==i for all bones
    idx=0x28
    assert all(struct.unpack_from('<H',d,arr+bs*i+idx)[0]==i for i in range(n))
    res=[]
    for i in range(n):
        b=arr+bs*i; par=struct.unpack_from('<H',d,b+idx+2)[0]; fl=struct.unpack_from('<I',d,b+idx+12)[0]
        srt=struct.unpack_from('<10f',d,b+0x38)
        res.append(dict(off=b,name=names[i],parent=par,flags=fl,s=srt[0:3],r=srt[3:7],t=srt[7:10],srt_off=b+0x38))
    return res,bs,idx
if __name__=='__main__':
    d=load(sys.argv[1]); B,bs,idx=bones(d); print(len(B),'bone size',hex(bs),'idx off',hex(idx))
    pat=sys.argv[2:] or ['Mant','Cape','Cloth']
    for i,b in enumerate(B):
        if any(p in b['name'] for p in pat):
            ch=[]; j=i
            while B[j]['parent']!=0xFFFF and len(ch)<12: j=B[j]['parent']; ch.append(B[j]['name'])
            print(i,b['name'],'<-',' <- '.join(ch[:3]),'| r',[round(x,3) for x in b['r']],'t',[round(x,3) for x in b['t']],hex(b['flags']))
