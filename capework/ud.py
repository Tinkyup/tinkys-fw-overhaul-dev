import sys,struct; sys.path.insert(0,'/home/claude/capework')
import skl
def userdata(d,b):
    ud=struct.unpack_from('<Q',d,b+8)[0]; n=struct.unpack_from('<H',d,b+0x32)[0]; out=[]
    for k in range(n):
        e=ud+0x40*k
        nm=skl.sstr(d,struct.unpack_from('<Q',d,e)[0]); dp=struct.unpack_from('<Q',d,e+8)[0]; cnt=struct.unpack_from('<I',d,e+0x10)[0]; ty=d[e+0x14]
        if ty==0: v=list(struct.unpack_from('<%di'%cnt,d,dp))
        elif ty==1: v=[round(x,4) for x in struct.unpack_from('<%df'%cnt,d,dp)]
        elif ty==2: v=[skl.sstr(d,struct.unpack_from('<Q',d,dp+8*i)[0]) for i in range(cnt)]
        else: v=bytes(d[dp:dp+cnt]).hex()
        out.append((nm,ty,v,dp))
    return out
if __name__=='__main__':
    d=skl.load(sys.argv[1]); B,_,_=skl.bones(d)
    for i,b in enumerate(B):
        if any(p in b['name'] for p in sys.argv[2:]):
            print(i,b['name'],[(n,v) for n,t,v,_ in userdata(d,b['off'])])
