import sys,struct,json,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core, fefw_save as fs
u=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
raw=open('in/Auto','rb').read()
p=bytearray(core.unpack(raw))
RID=1772963482371627242; ESM=0x1622079b
def targets(p):
    f=core.SaveFile(p); out=[]
    for x in f.units():
        g=core.gear(f,x)
        if x.person!=ESM and g and g.ride and g.ride.id==RID: out.append((f,x,g))
    return out
done=[]
while True:
    t=targets(p)
    if not t: break
    f,x,g=t[-1]
    p=bytearray(core.with_gear(f,x,g,None,g.legion))
    done.append(u.get('%08x'%x.person,{}).get('name'))
print('stripped:',done[::-1])
open('newpayload.bin','wb').write(p)
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104)
struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p)))
struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
