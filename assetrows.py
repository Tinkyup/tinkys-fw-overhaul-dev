import sys,struct; sys.path.insert(0,'/home/claude')
from isfile import IsFile
from isschema import Schema
class AT:
    def __init__(s,path):
        s.f=IsFile(open(path,'rb').read()); s.s=Schema(s.f)
        s.inst={i['name']:i for i in s.s.inst}
    def strarr(s,slot):
        f=s.f
        if slot not in f.ptr: return []
        cnt=struct.unpack_from('<H',f.data,slot-8)[0]; v=f.ptr[slot][1]
        return [f.target(v+8*k)[1] if (v+8*k) in f.ptr else None for k in range(cnt)]
    def str2(s,slot):  # string[,]
        f=s.f
        if slot not in f.ptr: return []
        cnt,es=struct.unpack_from('<HH',f.data,slot-8); v=f.ptr[slot][1]
        return [s.strarr(v+es*k+8) for k in range(cnt)]
    def field(s,sheet,r,name):
        i=s.inst[sheet]; t=s.s.types[i['type']]; fd=[x for x in t['fields'] if x[0]==name][0]
        o=i['rows']+t['rs']*r+fd[3]
        if fd[1]=='string': return s.f.target(o)[1] if o in s.f.ptr else None
        if fd[1]=='string[]': return s.strarr(o+8)
        if fd[1]=='string[,]': return s.str2(o+8)
        return bytes(s.f.data[o:o+fd[2]]).hex()
    def nrows(s,sheet): return s.inst[sheet]['count']
