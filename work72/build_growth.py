import sys,struct,json; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isfile import IsFile
PKG='/home/claude/today/FEFW_Mod_Update/romfs/GameData/'
G=IsFile(open(PKG+'Growth.bin','rb').read())
NEW=json.load(open('newlevels.json'))
TABLE={'Aswan':'LID_アスワン','Centurio':'LID_セントリオン','Smyrnos':'LID_スミルノス','Tahonia':'LID_タホウニア','Klapka':'LID_クラプカ','Nathan':'LID_ネイサン','Anna':'LID_アンナ','Creek':'LID_キリーク','Jurah':'LID_ジュラ','Kalla':'LID_カーラ','Credna':'LID_クレール','Theodora':'LID_セオドラ','Dietrich':'LID_ディートリヒ','Talimun':'LID_タリムーン','Cai':'LID_カイ','Aurora':'LID_アウロラ','Mars':'LID_マーズ','Kiroc':'LID_キロイカ','Castor':'LID_カストール','Fortuna':'LID_フォトナ'}
def name(n): return G.pstr(n) if not isinstance(n,str) else n
def hdr(lid):
    for lo,n in G.labels:
        if name(n)==lid: return lo
def allgid():
    m=0
    for lo,n in G.labels:
        if name(n).startswith('LID_'):
            c=struct.unpack_from('<H',G.data,lo+0x12)[0]; b=G.target(lo+0x20)[1]
            m=max([m,struct.unpack_from('<H',G.data,lo+0x16)[0]]+[struct.unpack_from('<H',G.data,b+72*k+0x16)[0] for k in range(c)])
    return m
TEMPLATE=None
def template():
    lo=hdr('LID_ジャスミン'); b=G.target(lo+0x20)[1]; return bytes(G.data[b:b+72])
def fillrow(at,lid,idx,gid,level,sid):
    G.data[at:at+72]=TEMPLATE
    struct.pack_into('<H',G.data,at+0x10,idx); struct.pack_into('<H',G.data,at+0x16,gid)
    G.data[at+0x20]=level; G.data[at+0x21]=0; G.data[at+0x22]=0
    G.set_ptr(at+0x08,('s',lid)); G.set_ptr(at+0x28,('s',sid)); G.ptr.pop(at+0x40,None)
    struct.pack_into('<HH',G.data,at+0x38,0,8)
def add_rows(lid,rows):
    lo=hdr(lid); c=struct.unpack_from('<H',G.data,lo+0x12)[0]; b=G.target(lo+0x20)[1]
    end=b+72*c; G.insert(end,72*len(rows))
    lo=hdr(lid); gid=allgid()
    for n,(lv,sid) in enumerate(rows): fillrow(end+72*n,lid,c+n,gid+1+n,lv,sid)
    struct.pack_into('<H',G.data,lo+0x12,c+len(rows))
def new_table(lid,rows):
    inst=308904
    while not (inst+0x28 in G.ptr and G.target(inst+0x28)[1]==12512): inst+=8   # find the instance record
    cnt=struct.unpack_from('<H',G.data,inst+0x12)[0]; first=G.target(inst+0x28)[1]; at=first+48*cnt
    G.insert(at,48)
    inst=[t-0x28 for t,(k,v) in G.ptr.items() if k=='d' and v==first and struct.unpack_from('<H',G.data,t-0x28+0x12)[0]==cnt][0]
    tpl=hdr('LID_ジャスミン'); G.data[at:at+48]=G.data[tpl:tpl+48]
    gid=allgid()+1; struct.pack_into('<H',G.data,at+0x10,cnt); struct.pack_into('<H',G.data,at+0x16,gid)
    G.set_ptr(at+0x08,('s',lid))
    blob=G.append(bytes(72*len(rows)))
    for n,(lv,sid) in enumerate(rows): fillrow(blob+72*n,lid,n,gid+1+n,lv,sid)
    struct.pack_into('<H',G.data,at+0x12,len(rows)); G.set_ptr(at+0x20,('d',blob))
    G.labels.append([at,lid]); G.labels.sort(key=lambda l:l[0])
    struct.pack_into('<H',G.data,inst+0x12,cnt+1)
TEMPLATE=template()
for unit,rows in NEW.items():
    rows=[tuple(r) for r in rows]
    lid=TABLE[unit]
    if hdr(lid) is None: new_table(lid,rows); print('new table',lid,rows)
    else: add_rows(lid,rows); print('added',lid,rows)
MOVE={'LID_イシュマール':{'SID_烈日の加護':20,'SID_烈日の加護＋':35},'LID_コウカ':{'SID_魔力増幅':20,'SID_魔力増幅＋':35},'LID_トロイア':{'SID_モディファイ':20,'SID_モディファイ＋':35}}
for lid,m in MOVE.items():
    lo=hdr(lid); c=struct.unpack_from('<H',G.data,lo+0x12)[0]; b=G.target(lo+0x20)[1]; left=dict(m)
    for k in range(c):
        e=b+72*k
        if (e+0x28) in G.ptr and G.target(e+0x28)[1] in left and G.data[e+0x21]==0:
            sid=G.target(e+0x28)[1]; print('move',lid,sid,G.data[e+0x20],'->',left[sid]); G.data[e+0x20]=left.pop(sid)
    assert not left,left
open('/home/claude/work72/Growth.bin','wb').write(G.encode())
