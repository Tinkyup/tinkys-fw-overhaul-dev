"""Execute the generated command and original menu dispatch on mock game records."""
from pathlib import Path
exec(Path(__file__).with_name('test_preview12.py').read_text().split('visible=set();writes=[]')[0])
from preview12_blessing import names,var,cmd
labels=json.loads((D/'labels.json').read_text())
for a,v in [(0x216aed0,pad),(pad,scene),(unit+0x1b8,group),(person+8,person+256),(store+160,vec),(vec+8,ext),(vec+16,ext+192),(0x216b010,pad+8),(pad+8,menu),(0x220f890,menu),(0x216a8c0,pad+16),(pad+16,pad+24),(pad+24+64,pad+128),(pad+128,pad+256),(pad+264,pad+512)]:
 put(a,v)
def string(a,s):wr(a,s.encode()+b'\0')
string(pad+512,cmd)
put(scene+28,255,1)
for i,n in enumerate(names):
 r=ext+32*i;d=ext+512+256*i
 put(r,i+2,4);put(r+16,d);put(d+8,d+128);string(d+128,'MIR_'+n);put(d+88,100,2)
def stub(u,pc,*args):
 if pc in (0x1890ed0,0x1890f64):u.reg_write(UC_ARM64_REG_PC,x(30) if pc==0x1890f64 else pc+4);return
 if pc==0x65cd00:
  assert get(x(1))==fnv(var)
  x(0,val)
 elif pc in [0x1a2ec50,0x6ec490]:x(0,unit)
 elif pc in [0x746ea0,0x917980,0x9ec820]:x(0,0)
 elif pc==0x1a41fd0:x(0,bytes(emu.mem_read(x(0),128)).index(0))
 else:return
 u.reg_write(UC_ARM64_REG_PC,x(30))
emu.hook_add(UC_HOOK_CODE,stub)
def run(a,end=0x2400000):
 x(30,end)
 emu.emu_start(labels[a] if isinstance(a,str) else a,end,count=5000)
 assert emu.reg_read(UC_ARM64_REG_PC)==end
 return x(0)
x(19,pad)
string(person+256,'PID_カイ')
assert not run('eligible')
for i,n in enumerate(names):
 string(person+256,'PID_'+n)
 assert run('eligible')==ext+32*i
 x(0,get(ext+32*i+16))
 assert run('discount')==50
 string(person+256,'PID_カイ');x(0,get(ext+32*i+16))
 assert run('discount')==100
 string(person+256,'PID_'+n)
 run(0x1a336c8,0x1a3376c)
 assert get(menu+20,1)==15 and get(menu+40,4)==i+2 and get(menu+152,4)==26
 assert get(val+32,4)==256+(2<<i)-1
 x(19,ext+32*i);x(24,pad)
 run(0x763c08,0x763c1c)
 assert get(scene+28,1)==i+2 and get(val+32,4)==(2<<i)-1
 string(person+256,'PID_'+names[(i+1)%6])
 assert not run('eligible')
 put(scene+28,255,1);string(person+256,'PID_'+n)
 assert not run('eligible')
 x(19,pad)
print('Six owner checks, native blessing dispatch, prices, non-stacking and reuse passed')
