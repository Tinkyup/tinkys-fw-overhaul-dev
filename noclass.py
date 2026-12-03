import sys,struct,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
NC=0xf55f5af3
raw=open('in/Auto','rb').read(); p=bytearray(core.unpack(raw)); open('payload.bin','wb').write(p)
n=len(core.SaveFile(p).units()); added=0
for i in range(n-1,-1,-1):
    f=core.SaveFile(p); x=f.units()[i]
    if NC not in {c for c,_,_ in x.classes}:
        p=bytearray(core.with_lists(f,x,list(x.masteries),list(x.classes)+[(NC,254,4)])); added+=1
print('added to',added,'of',n)
us=core.SaveFile(p).units()
print('all have it',all(NC in {c for c,_,_ in x.classes} for x in us),'counts',sorted({len(x.classes) for x in us}))
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104)
struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p)))
struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
