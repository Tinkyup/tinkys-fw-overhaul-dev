"""Map imported functions by relocation symbol, never by PLT slot number."""
from pages import pair
from common import *
def imports(folder,x,idx):
    hdr=(folder/'exefs/main').read_bytes()
    ro,data=[(root/f'deliver195/patch12/seg{idx}{s}').read_bytes() for s in (1,2)]
    for k,seg in enumerate((ro,data),1):assert hashlib.sha256(seg).digest()==hdr[160+k*32:192+k*32]
    r=struct.unpack_from('<I',hdr,0x24)[0]
    d=struct.unpack_from('<I',hdr,0x34)[0]
    mo=int(x[1])
    start=mo+struct.unpack_from('<I',ro,mo-r+4)[0]-d
    tags={}
    for t in range(start,len(data)-15,16):
        k,v=struct.unpack_from('<QQ',data,t)
        if k==0:break
        tags[k]=v
    got={}
    for t in range(tags[23]-r,tags[23]-r+tags[2],24):
        addr,info,addend=struct.unpack_from('<QQq',ro,t)
        assert info&0xffffffff==1026
        name=tags[5]-r+struct.unpack_from('<I',ro,tags[6]-r+(info>>32)*24)[0]
        got[addr]=ro[name:ro.index(0,name)]
    table={}
    for p in range(len(x)-len(got)*4,len(x),4):
        addr=pair(p*4,int(x[p]),int(x[p+1]))
        assert int(x[p+3])==0xd61f0220 and addr in got
        table[got[addr]]=p*4
    assert len(table)==len(got)
    return table
def link(x,y):
    a,b=imports(old,x,0),imports(native,y,1)
    return {v:b[k] for k,v in a.items() if k in b}
