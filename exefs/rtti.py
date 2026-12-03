import struct,numpy as np,sys
mem=open('main.mem','rb').read()
def cstr(a):
    b=mem.find(b'\x00',a); return mem[a:b].decode('utf-8','replace')
def q(a): return struct.unpack_from('<Q',mem,a)[0]
Q=np.frombuffer(mem[:len(mem)//8*8],dtype='<u8')
def find_ptr(v): return [int(i)*8 for i in np.nonzero(Q==v)[0]]
def ti_name(ti): return cstr(q(ti+8))
def vtables_for(ti):
    return [a-8 for a in find_ptr(ti)]   # vtable: [offset_to_top][typeinfo][fn0...]
if __name__=='__main__':
    for t in sys.argv[1:]:
        ti=int(t,16); print(hex(ti),ti_name(ti),'vtables at',[hex(v) for v in vtables_for(ti)])
