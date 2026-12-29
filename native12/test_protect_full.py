"""Protect in the built native 1.2 patch, run in Unicorn from the stock call sites: Full hides only the bystanders and shows exactly them again,
Simple hides nobody. Also runs the game's own zoom-in of a Protect scene (flag 0x40): camera mode 3, native hide bit clear."""
import os,struct,sys
from pathlib import Path
here=Path(__file__).resolve().parents[1]
if os.getenv('PROTECT_IMAGE'):img=Path(os.environ['PROTECT_IMAGE']).read_bytes()
else:
    from common import *
    sys.path.insert(0,str(root/'deliver195/arm-test/root/usr/lib/python3/dist-packages'))
    img=bytearray(0x2400000)
    for k,at in enumerate((0,0x1a76000,0x1fcc000)):   # text, rodata, data (the zoom-in's tables)
        seg=(root/f'deliver195/patch12/seg1{k}').read_bytes();img[at:at+len(seg)]=seg
    blob=(work/(work/'latest.txt').read_text().strip()/'Candidates/Mods.ips.disabled').read_bytes()
    for k in range(5,len(blob)-4,10):
        p,n=struct.unpack_from('>IH',blob,k);assert n==4
        img[p-256:p-252]=blob[k+6:k+10]
from unicorn import *
from unicorn.arm64_const import *
STOP=0x3f0000
pac={0xd503237f:0xd503201f,0xd50323ff:0xd503201f,0xd65f0fff:0xd65f03c0}   # pointer signing plays no part here
u=Uc(UC_ARCH_ARM64,UC_MODE_ARM);u.mem_map(0,0x2800000);u.mem_map(0x3000000,0x400000);u.mem_write(0,bytes(img))
words=struct.unpack('<49152I',bytes(img[0x10f0000:0x1120000]))
u.mem_write(0x10f0000,struct.pack('<49152I',*(pac.get(w,w) for w in words)))
def put(a,v,n=8):u.mem_write(a,v.to_bytes(n,'little'))
def get(a,n=8):return int.from_bytes(u.mem_read(a,n),'little')
def reg(i,v=None):
    r=UC_ARM64_REG_X0+i if i<29 else {29:UC_ARM64_REG_X29,30:UC_ARM64_REG_X30}[i]
    if v is None:return u.reg_read(r)
    u.reg_write(r,v)
def run(a,end):
    u.reg_write(UC_ARM64_REG_SP,0x33f0000);u.emu_start(a,end,count=20000)
    assert u.reg_read(UC_ARM64_REG_PC)==end and u.reg_read(UC_ARM64_REG_SP)==0x33f0000,hex(u.reg_read(UC_ARM64_REG_PC))
table,info,board,got,armies=0x3010000,0x3011000,0x3020000,0x3012000,0x3100000
MODE,HIDF=0x2259380,0x22f4de4
def scene(flags,mode,slot,native=0):
    put(0x21b11b8,got);put(got,table);put(table+8,info);put(info+0x70,flags,4);put(info+0x74,1<<31,4)
    put(0x2283760,board);put(board+0x4b8,native|16,4);put(MODE,mode,4)
    put(0x224a358,board+0x1000);put(board+0x1038,armies)
    put(HIDF,0,4);put(0x22f4f44,0,4)
    for i in range(6):
        c=0x3030000+i*0x1000;m=c+0x800;unit=0x3040000+i*0x2000;node=unit+0x800;who=unit+0x400
        # 0 foe, 1 ally, 2 guard, 3 bystander in the fourth slot, 4 and 5 bystanders on the map
        put(c+0x58,m);put(m+8,node);put(c+0x60,slot,4);put(c+0x2a4,0,4)
        put(unit+8,who);put(who+0x1a0,8,4);put(unit+0xe8,node);put(unit+0xf0,unit+0x700);put(unit+0xf8,unit+0x710)
        put(unit+0x700,node+0x200);put(unit+0x708,node+0x400);put(unit+0x1b0,0)
        for off,on in ((0,1),(0x200,1),(0x400,0)):put(node+off+0x120,on,1);put(node+off+0x126,0,2)
    for k,first in enumerate((1,0,3,4)):put(armies+0x87be0+24*k,0x3040000+first*0x2000)
    put(0x3040000+1*0x2000+0x1b0,0x3040000+2*0x2000);put(0x3040000+4*0x2000+0x1b0,0x3040000+5*0x2000)
    for s,i in ((slot,2),(5-slot,3),(3-slot,0),(slot-2,1)):put(table+0x28+24*s,0x3030000+i*0x1000)
state=lambda i:[get(0x3040800+i*0x2000+off+0x120,1) for off in (0,0x200,0x400)]
pinned=lambda i:get(0x3040400+i*0x2000+0x1a0,4)>>27&1
def update():
    reg(19,0x3032000);run(0x108f0f0,0x108f0f4);assert reg(0)==0x3032000+0x1f0
calls=[]
def native(q,a,n,d):
    if a in (0x11155d0,0x7c9e80) or d!=1:calls.append(a);q.reg_write(UC_ARM64_REG_PC,reg(30))
u.hook_add(UC_HOOK_CODE,native,0,begin=0x11155d0,end=0x11155d0)
ON,OFF=[1,1,0],[0,0,0]
def leave():
    # The mod's exit runs whole; only the engine calls in it are stand-ins.
    seen=[]
    def stub(q,a,n,d):
        if a!=STOP and (a<0x1000000 or a>0x1a00000) and get(a,4) in (0xd503237f,):seen.append(a);q.reg_write(UC_ARM64_REG_PC,reg(30))
    h=u.hook_add(UC_HOOK_CODE,stub);reg(30,STOP);reg(19,0x3032000);run(0x10fdb10,STOP);u.hook_del(h)
for slot in (2,3):
    for flags,mode,bit,hides in [(0x40,3,0,1),(0x140,3,0,1),(0x40,3,4,1),(0x100040,3,0,1),
                                 (0x8040,1,0,0),(0x8040,3,0,0),(0x40,1,0,0),(0x40,1,4,0),(0x2040,3,0,0),(0xc0,3,0,0),(0x8000,1,0,0)]:
        scene(flags,mode,slot,bit);update()
        assert [state(i) for i in range(6)]==[ON]*3+[OFF if hides else ON]*3,(slot,hex(flags),mode)
        assert get(board+0x4b8,4)==bit|16 and get(HIDF,4)==hides
        assert [pinned(i) for i in range(6)]==([1]*6 if hides else [1]*3+[0]*3 if flags==0x8040 and mode==3 else [0]*6)
        if not hides:continue
        put(0x3040800+4*0x2000+0x120,1,1);update();assert state(4)==OFF          # shown again by the engine: hidden again
        calls.clear();leave();assert calls==[0x11155d0] and get(MODE,4)==1       # the full scene's own exit
        assert all(state(i)==ON for i in range(6)) and get(HIDF,4)==0 and not any(pinned(i) for i in range(6))
        scene(flags,mode,slot,bit);update();assert state(5)==OFF                 # ended another way: the next scene shows them
        reg(8,0x1234);reg(19,0x3050000);reg(20,0x3060000);run(0x1111f18,0x1111f1c)
        assert reg(8)==0x1234 and all(state(i)==ON for i in range(6)) and get(HIDF,4)==0
    scene(0x40,3,slot);put(0x3030000+0x58,0);update();assert all(state(i)==ON for i in range(6))   # no model yet: nobody
    scene(0x40,3,slot);put(info+0x74,0,4);update();assert all(state(i)==ON for i in range(6))      # not a Protect scene
# The native zoom-in. Its lambdas are the invoke entries (+0x30) of the tables it queues.
first={}
for flags,bits in ((0x40,0),(0x40,1),(0x40,2),(0x100040,0),(0xc0,0)):
    cmd=0x3070000;put(0x21b11b8,got);put(got,table);put(table+8,info);put(info+0x70,flags,4);put(0x2283760,board);put(board+0x4b8,bits,4)
    put(cmd+0xa0,cmd+0x1000);put(cmd+0xa8,cmd+0x2000);put(cmd+0x1010,0)
    def skip(q,a,n,d):
        if not 0x1115a00<=a<0x1115f60:q.reg_write(UC_ARM64_REG_PC,reg(30))
    h=u.hook_add(UC_HOOK_CODE,skip);reg(0,cmd);reg(30,STOP);u.reg_write(UC_ARM64_REG_SP,0x33f0000)
    try:u.emu_start(0x1115a00,0x1115f54,count=3000)
    except UcError:pass
    u.hook_del(h);first[flags,bits]=get(cmd+0x1010)
print('zoom-in queues',{(hex(a),b):hex(v) for (a,b),v in first.items()})
assert all(first.values()) and len(set(first.values()))==5
def hidden(entry):
    seen=[];put(MODE,1,4);put(board+0x4b8,0,4);put(board+0x278,1,4);put(0x2283760,board)
    def skip(q,a,n,d):
        if not entry<=a<entry+0x110:seen.append(a);q.reg_write(UC_ARM64_REG_PC,reg(30))
    h=u.hook_add(UC_HOOK_CODE,skip);reg(30,STOP);u.reg_write(UC_ARM64_REG_SP,0x33f0000)
    u.emu_start(entry,STOP,count=3000);u.hook_del(h);return 0x11156c0 in seen,get(MODE,4)
for (flags,bits),table_ in first.items():
    if flags==0xc0:continue
    entry=get(table_+0x30);assert hidden(entry)==(False,3),hex(entry)
print('Protect: both guard slots, 11 camera states; Full hides and restores only the bystanders, Simple hides nobody')
