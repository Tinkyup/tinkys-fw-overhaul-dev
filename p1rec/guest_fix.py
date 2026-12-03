import struct,subprocess,sys,glob
D='/home/claude/out143/04007EF01F8AE000/Enemy Levels Whole Army/exefs/'
p=glob.glob(D+'*.ips')[0]
def asm(addr,lines):
    src='\n'.join(lines)
    r=subprocess.run(['llvm-mc','-triple=aarch64','-mattr=+v8.3a','-show-encoding','--filetype=obj','-o','/tmp/g.o'],input=src.encode(),capture_output=True)
    assert r.returncode==0,r.stderr
    subprocess.run(['llvm-objcopy','-O','binary','-j','.text','/tmp/g.o','/tmp/g.bin'],check=True)
    return open('/tmp/g.bin','rb').read()
A=0x122f988
# branch targets as relative labels (llvm-mc can't take absolute addresses here)
code=asm(A,[
 'tbz w0,#0, count',          # not a guest -> count it
 'ldr x8,[x20,#0x188]',       # unit -> Person
 'cbz x8, skip',
 'ldrb w8,[x8,#0x31]',        # Person flags
 'tbz w8,#0, skip',           # guest without the roster bit (prologue copies, temporary units) -> skip
 'b count',                   # roster guest (route replay army) -> count
 '.space %d'%(0x122f9b0-0x122f988-24),
 'count:',
 '.space %d'%(0x122fa8c-0x122f9b0),
 'skip:',
])[:24]
mem=open('/home/claude/exefs/main.mem','rb').read()
d=open(p,'rb').read(); i=5; recs=[]
while d[i:i+4]!=b'EEOF':
    off=struct.unpack('>I',d[i:i+4])[0]; n=struct.unpack('>H',d[i+4:i+6])[0]; recs.append([off,d[i+6:i+6+n]]); i+=6+n
n0=len(recs)
recs=[r for r in recs if r[0]-0x100 not in (0x122f908,0x122f988)]
assert len(recs)==n0-2
recs.append([A+0x100,code])
out=b'IPS32'+b''.join(struct.pack('>IH',o,len(b))+b for o,b in sorted(recs))+b'EEOF'
open(p,'wb').write(out)
# check no overlap
rs=sorted((o,o+len(b)) for o,b in recs)
assert all(rs[k][1]<=rs[k+1][0] for k in range(len(rs)-1))
print('records',n0,'->',len(recs)); print(code.hex())
