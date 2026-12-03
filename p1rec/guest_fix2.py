import struct,subprocess,glob
D='/home/claude/out143/04007EF01F8AE000/Enemy Levels Whole Army/exefs/'
p=glob.glob(D+'*.ips')[0]
A=0x122f988
lines=['tbz w0,#0, count','ldr x8,[x20,#0x188]','cbz x8, skip','ldrb w9,[x8,#0x31]','tbz w9,#0, skip',
       'ldrb w9,[x8,#0x30]','cmp w9,#39','b.eq skip','b count']   # roster guests only, never Eshmel (roster no. 39)
src='\n'.join(lines+['.space %d'%(0x122f9b0-A-4*len(lines)),'count:','.space %d'%(0x122fa8c-0x122f9b0),'skip:'])
r=subprocess.run(['llvm-mc','-triple=aarch64','--filetype=obj','-o','/tmp/g.o'],input=src.encode(),capture_output=True); assert r.returncode==0,r.stderr
subprocess.run(['llvm-objcopy','-O','binary','-j','.text','/tmp/g.o','/tmp/g.bin'],check=True)
code=open('/tmp/g.bin','rb').read()[:4*len(lines)]; assert A+len(code)<=0x122f9b0
d=open(p,'rb').read(); i=5; recs=[]
while d[i:i+4]!=b'EEOF':
    off=struct.unpack('>I',d[i:i+4])[0]; n=struct.unpack('>H',d[i+4:i+6])[0]; recs.append([off,d[i+6:i+6+n]]); i+=6+n
n0=len(recs); recs=[r for r in recs if r[0]-0x100!=A]; assert len(recs)==n0-1
recs.append([A+0x100,code])
rs=sorted((o,o+len(b)) for o,b in recs); assert all(rs[k][1]<=rs[k+1][0] for k in range(len(rs)-1))
open(p,'wb').write(b'IPS32'+b''.join(struct.pack('>IH',o,len(b))+b for o,b in sorted(recs))+b'EEOF')
mem=bytearray(open('/home/claude/exefs/main.mem','rb').read())
for o,b in recs: mem[o-0x100:o-0x100+len(b)]=b
open('/tmp/patched.mem','wb').write(mem); print('records',len(recs))
