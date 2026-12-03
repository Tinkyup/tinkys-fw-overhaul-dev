import struct,sys; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
from isschema import Schema
from dump import key,cell
def find(F,S,k):
    i=S.inst[0]; t=S.types[i['type']]
    for r in range(i['count']):
        o=i['rows']+t['rs']*r
        if key(F,o)==k: return o
def add_row(F,S,tkey,newkey):
    i=S.inst[0]; t=S.types[i['type']]; rs=t['rs']; tmpl=find(F,S,tkey)
    end=i['rows']+rs*i['count']; assert tmpl<end
    F.insert(end,rs)
    F.data[end:end+rs]=F.data[tmpl:tmpl+rs]
    for sl,v in list(F.ptr.items()):
        if tmpl<=sl<tmpl+rs: F.ptr[end+sl-tmpl]=v; F.slot_order.append(end+sl-tmpl)
    F.set_ptr(end+8,('s',newkey))
    F.labels.append([end,newkey]); F.labels.sort(key=lambda l:l[0])
    at=i['at']+(rs if i['at']>=end else 0)
    struct.pack_into('<H',F.data,at+0x12,i['count']+1)
    return end
def set_strlist(F,a,items):
    """string[] field at absolute offset a"""
    arr=F.append(bytes(8*len(items)))
    for j,s in enumerate(items): F.set_ptr(arr+8*j,('s',s))
    struct.pack_into('<HH',F.data,a,len(items),8); F.set_ptr(a+8,('d',arr))
