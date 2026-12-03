import sys,struct; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work33')
from isfile import IsFile
from isschema import Schema
from dump import key,cell
from addrow import add_row
class SK:
    def __init__(s,path):
        s.K=IsFile(open(path,'rb').read()); s.reload(); s.log=[]
    def reload(s):
        s.K=IsFile(s.K.encode()); s.S=Schema(s.K); s.i=s.S.inst[0]; s.t=s.S.types[s.i['type']]; s.F=s.t['fields']
        s.rows={key(s.K,s.i['rows']+s.t['rs']*r):s.i['rows']+s.t['rs']*r for r in range(s.i['count'])}
    def o(s,k): return s.rows[k]
    def get(s,k,j): return cell(s.K,s.o(k),s.F[j])
    def num(s,k,j,v):
        n,ty,sz,off=s.F[j][:4]
        fmt={'s8':'<b','u8':'<B','b8':'<B','s16':'<h','u16':'<H','b16':'<H','s32':'<i','u32':'<I'}[ty]
        struct.pack_into(fmt,s.K.data,s.o(k)+off,v); s.log.append((k,s.F[j][0],v))
    def strs(s,k,j,items):
        a=s.o(k)+s.F[j][3]; es=8 if s.F[j][1]=='string[]' else 16
        if not items: struct.pack_into('<HH',s.K.data,a,0,es); s.K.ptr.pop(a+8,None); s.log.append((k,s.F[j][0],[])); return
        arr=s.K.append(bytes(es*len(items)))
        for n,x in enumerate(items): s.K.set_ptr(arr+es*n,('s',x))
        struct.pack_into('<HH',s.K.data,a,len(items),es); s.K.set_ptr(a+8,('d',arr)); s.log.append((k,s.F[j][0],items))
    def nested(s,k,j,lists):
        a=s.o(k)+s.F[j][3]
        if not lists: struct.pack_into('<HH',s.K.data,a,0,16); s.K.ptr.pop(a+8,None); s.log.append((k,s.F[j][0],[])); return
        # the game's own files: string[,] inner lists have 8-byte elements, data[,] 16-byte (checked on every base table)
        ty=s.F[j][1]; assert ty in ('string[,]','data[,]'),(s.F[j][0],ty); ie=8 if ty=='string[,]' else 16
        outer=s.K.append(bytes(16*len(lists)))
        for m,cs in enumerate(lists):
            inner=s.K.append(bytes(ie*len(cs)))
            for n,x in enumerate(cs): s.K.set_ptr(inner+ie*n,('s',x))
            struct.pack_into('<HH',s.K.data,outer+16*m,len(cs),ie); s.K.set_ptr(outer+16*m+8,('d',inner))
        struct.pack_into('<HH',s.K.data,a,len(lists),16); s.K.set_ptr(a+8,('d',outer)); s.log.append((k,s.F[j][0],lists))
    def val(s,k,v):   # 値 s16[] single value
        a=s.o(k)+s.F[39][3]; arr=s.K.append(struct.pack('<h',v)+bytes(6))
        struct.pack_into('<HH',s.K.data,a,1,2); s.K.set_ptr(a+8,('d',arr)); s.log.append((k,'値',v))
    def sptr(s,k,j,text):
        s.K.set_ptr(s.o(k)+s.F[j][3],('s',text)); s.log.append((k,s.F[j][0],text))
    def clone(s,src,new):
        assert src in s.rows and new not in s.rows,(src,new)
        cnt=s.i['count']; gmax=max(struct.unpack_from('<H',s.K.data,s.i['rows']+s.t['rs']*r+0x16)[0] for r in range(cnt))
        o=add_row(s.K,s.S,src,new); struct.pack_into('<H',s.K.data,o+0x10,cnt); struct.pack_into('<H',s.K.data,o+0x16,gmax+1)
        s.reload(); s.log.append((new,'cloned from',src)); return new
    def save(s,path): open(path,'wb').write(s.K.encode())
