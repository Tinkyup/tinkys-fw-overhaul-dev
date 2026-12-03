"""Growth.bin: Orchel learns Predictive Sense+ (Lv 20) and ++ (Lv 35); Theodora learns Direct Hit++ (Lv 35)."""
import sys,struct
sys.path.insert(0,'/home/claude')
from isfile import IsFile
P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Growth.bin'
G=IsFile(open('/home/claude/p1rec/Growth.before_orchel_theo.bin','rb').read())
name=lambda n: G.pstr(n) if not isinstance(n,str) else n
def hdr(lid):
    for lo,n in G.labels:
        if name(n)==lid: return lo
def rows_of(lid):
    lo=hdr(lid); c=struct.unpack_from('<H',G.data,lo+0x12)[0]; b=G.target(lo+0x20)[1]; return lo,c,b
def allgid():
    m=0
    for lo,n in G.labels:
        if name(n).startswith('LID_'):
            _,c,b=rows_of(name(n))
            m=max([m,struct.unpack_from('<H',G.data,lo+0x16)[0]]+[struct.unpack_from('<H',G.data,b+72*k+0x16)[0] for k in range(c)])
    return m
_,_,b=rows_of('LID_ジャスミン'); TEMPLATE=bytes(G.data[b:b+72])
def fillrow(at,lid,idx,gid,row):
    lv,ty,rk,sid=row
    G.data[at:at+72]=TEMPLATE
    struct.pack_into('<H',G.data,at+0x10,idx); struct.pack_into('<H',G.data,at+0x16,gid)
    G.data[at+0x20]=lv; G.data[at+0x21]=ty; G.data[at+0x22]=rk
    G.set_ptr(at+0x08,('s',lid)); G.set_ptr(at+0x28,('s',sid)); G.ptr.pop(at+0x40,None)
    struct.pack_into('<HH',G.data,at+0x38,0,8)
def add_rows(lid,rows):
    lo,c,b=rows_of(lid); end=b+72*c; G.insert(end,72*len(rows))
    lo=hdr(lid); gid=allgid()
    for n,row in enumerate(rows): fillrow(end+72*n,lid,c+n,gid+1+n,row)
    struct.pack_into('<H',G.data,lo+0x12,c+len(rows))
add_rows('LID_オルヘル',[(20,0,0,'SID_夜光＋'),(35,0,0,'SID_夜光＋＋')])
add_rows('LID_セオドラ',[(35,0,0,'SID_直撃＋＋')])
open(P,'wb').write(G.encode())
