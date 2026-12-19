"""Offline Protect visibility regression. Run with python3 and Unicorn 2."""
from pathlib import Path
import sys
def main():
    from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, uc_version
    from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_S2
    print('emulator',uc_version())
    import struct
    base=Path(__file__).resolve().parents[1]
    emu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
    emu.mem_map(0x100000,0x2400000)
    emu.mem_map(0x3000000,0x400000)
    wr=emu.mem_write
    rd=lambda a,n:bytes(emu.mem_read(a,n))
    def put(a,v,n=8):wr(a,v.to_bytes(n,'little'))
    def get(a,n=8):return int.from_bytes(rd(a,n),'little')
    def x(n,v=None):
     r=getattr(sys.modules['unicorn.arm64_const'],'UC_ARM64_REG_X'+str(n))
     if v is not None:emu.reg_write(r,v)
     return emu.reg_read(r)
    raw=next((base/'out143').glob('04007EF01F8AE000/Mods/exefs/DB93*.ips')).read_bytes()
    i=5
    while raw[i:i+4]!=b'EEOF':
     a,n=struct.unpack_from('>IH',raw,i);i+=6
     assert n
     wr(a-256,raw[i:i+n]);i+=n

    def run(a):
     x(30,0x2400000)
     emu.reg_write(UC_ARM64_REG_SP,0x33ff000)
     emu.emu_start(a,0x108964c,count=8000)
     assert emu.reg_read(UC_ARM64_REG_PC)==0x108964c

    scene=0x3260000;table=scene+0x100;guard=0x3020000;foe=0x3030000;ally=0x3040000;ref=0x3050000
    put(0x216b488,scene);put(scene,table);put(table+8,scene+0x200)
    def vec(a,x,z):wr(a,struct.pack('ff',x,z))
    def read(a):return struct.unpack('ff',rd(a,8))
    def motion(u,a,n,arg):assert (u.reg_read(UC_ARM64_REG_S2)==0)==(x(1)==0x6c4e9ec9);u.reg_write(UC_ARM64_REG_PC,x(30))
    emu.hook_add(UC_HOOK_CODE,motion,begin=0x1097fc0,end=0x1097fc0)
    put(scene+0x274,1<<31,4);model=0x3060000
    put(guard+0x50,ref);put(ref+8,1);put(guard+0x58,model);put(model+0x130,model+0x400);put(model+0x410,0x3f800000,4)
    put(guard+0x170,model+0x800);put(guard+0x268,guard)
    def trial(slot,dx,dz,fx,fz,drift,stale):
     put(0x22b3f44,0,4);put(guard+0x60,slot,4);put(guard+0x2a4,0x3f800000 if stale else 0,4)
     for side in (0,1):
      put(table+24*side+0x20,ref);put(table+24*side+0x28,foe if side==3-slot else ally)
     vec(guard+0x28,10+dx,10+dz);vec(ally+0x28,10,10);vec(foe+0x28,10+fx,10+fz)
     for frame in range(10):
      if drift and frame>0:
       vec(guard+0x28,10+dx,10+dz);vec(ally+0x28,10,10)
      x(0,guard+0x260);run(0x1089540)
      if get(0x22b3f44,4)==1: break
     return frame,read(guard+0x28),read(ally+0x28)
    # Three participants and a bystander, each with a child model.
    board=0x3110000
    put(0x2243630,board)
    put(0x220a350,board+0x1000)
    put(board+0x1038,board+0x2000)
    nodes=[]
    for i in range(4):
     u=0x3220000+i*0x3000
     node=u+0x800
     put(board+0x2000+0x87be0+24*i,u)
     put(u+8,u+0x400)
     put(u+0xe8,node);put(u+0xf0,u+0x600);put(u+0xf8,u+0x608)
     put(u+0x600,node+0x400)
     nodes.append(node)
    # Stub engine calls only. Check the patch actually requests native restoration.
    calls=[]
    def native(cpu,address,size,data):
     calls.append(address)
     cpu.reg_write(UC_ARM64_REG_PC,x(30))
    for entry in (0x110ce70,0x7c9360):
     emu.hook_add(UC_HOOK_CODE,native,begin=entry,end=entry)
    for slot in [2,3]:
     for i,actor in enumerate([foe,ally,guard]):
      put(table+24*(slot if i==2 else (3-slot if i==0 else slot-2))+0x28,actor)
      put(actor+0x58,model+0x1000*i)
      put(model+0x1000*i+8,nodes[i])
      put(model+0x1000*i+0x130,model+0x400)
     # Even a bystander occupying the fourth scene slot must disappear.
     other=0x3070000
     put(table+24*(5-slot)+0x28,other)
     put(other+0x58,model+0x3000)
     put(model+0x3008,nodes[3])
     for camera,hidden,flags in [(1,0,64),(1,4,64),(3,0,64),(3,4,0x2040),(3,4,0x140),(3,4,0xc0),(3,4,64)]:
      for node in nodes:
       put(node+0x120,1,1);put(node+0x520,1,1);put(node-0x260,8,4)
      put(board+0x4b8,hidden|16,4);put(0x2219380,camera,4);put(scene+0x270,flags,4)
      t,g,a=trial(slot,0,5,-5,0,0,0)
      got=[(get(node+0x120,1),get(node+0x520,1),get(node-0x260,4)) for node in nodes]
      full=camera==3 and hidden and flags==64
      assert g==(10,10) and a[0]==14.5 and abs(a[1]-10)==1.5
      assert get(board+0x4b8,4)==hidden|16
      assert got==([(1,1,0x8000008)]*3+[(0,0,0x8000008)] if full else [(1,1,0x8000008)]*3+[(1,1,8)] if flags==64 else [(1,1,8)]*4)
      def frame():
       x(19,guard)
       emu.emu_start(0x1086b50,0x1086b54,count=8000)
       assert emu.reg_read(UC_ARM64_REG_PC)==0x1086b54
       assert read(guard+0x28)==g and read(ally+0x28)==a
       assert all(get(n+off,1)==1 for n in nodes[:3] for off in (0x120,0x520))
       return [get(nodes[3]+off,1) for off in (0x120,0x520)]
      put(nodes[3]+0x120,1,1);put(nodes[3]+0x520,1,1)
      assert frame()==([0,0] if full else [1,1])
      if flags==64:
       # Both camera and hide bit may arrive after placement.
       put(0x2219380,3,4);put(board+0x4b8,20,4)
       assert frame()==[0,0]
       calls.clear()
       x(30,0x2400000)
       emu.emu_start(0x10f5490,0x2400000,count=8000)
       assert calls==[0x110ce70,0x7c9360]
       assert get(0x2219380,4)==1
       assert all(get(node-0x260,4)==8 for node in nodes)
    # Feed the hook into the native distance check and actual XYZ stores.
    from unicorn.arm64_const import UC_ARM64_REG_Q7,UC_ARM64_REG_S4,UC_ARM64_REG_S5,UC_ARM64_REG_S6
    mem=(base/'exefs/main.mem').read_bytes()
    wr(0x82115c,mem[0x82115c:0x8211a4])
    def advance(node):
     x(20,node);put(guard+0xe8,node);x(19,guard)
     emu.reg_write(UC_ARM64_REG_Q7,0)
     for r in (UC_ARM64_REG_S4,UC_ARM64_REG_S5,UC_ARM64_REG_S6):
      emu.reg_write(r,0)
     emu.emu_start(0x821158,0x8211a4,count=300)
     assert emu.reg_read(UC_ARM64_REG_PC)==0x8211a4
     return struct.unpack('fff',rd(node+0x130,12))
    for slot in (2,3):
     for i,actor in enumerate([foe,ally,guard]):
      put(table+24*(slot if i==2 else (3-slot if i==0 else slot-2))+0x28,actor)
     put(table+24*(5-slot)+0x28,other)
     for camera,hidden in [(1,0),(3,4)]:
      put(board+0x4b8,hidden|16,4);put(0x2219380,camera,4);put(scene+0x270,64,4)
      trial(slot,0,5,-5,0,0,0)
      x(30,0x2400000)
      emu.emu_start(0x10f5490,0x2400000,count=8000)
      for node in nodes:wr(node+0x130,struct.pack('ffff',6,3,-6,0))
      assert advance(nodes[0])==advance(nodes[3])==(0,0,0)
      for node in nodes[1:3]:
       values=[advance(node) for _ in range(12)]
       assert values[-1]==(0,0,0)
       if camera==1:
        assert 6>values[0][0]>5 and all(a[0]>b[0] for a,b in zip(values,values[1:]))
        assert all(x==2*y==-z for x,y,z in values)
       else: assert values==[(0,0,0)]*12
      assert get(0x22b3df8)==0
    print('Simple Protect return passed, two actors only, 12 updates, both sides')
    print('Protect visibility passed for both guard slots across seven camera states')

if __name__=='__main__':
    main()
