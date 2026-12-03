import sys,struct,zstandard
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_save as fs, fefw_core as core
raw=bytearray(open('in/Auto','rb').read())
p=bytearray(zstandard.ZstdDecompressor().decompress(bytes(raw[0x124:])))
f=core.SaveFile(p)
us=f.units()
cai=[x for x in us if x.person==0x3d853178]; esm=[x for x in us if x.person==0x1622079b]
assert len(cai)==1 and len(esm)==1
c=cai[0]; t=core.tail_at(p,c.start,c.end); off=t-9
te=core.tail_at(p,esm[0].start,esm[0].end)
assert p[off]==0x36 and p[te-9]==0x36
p[off]=0
print('patched Cai handle at payload offset',hex(off))
# no other live unit should share a nonzero handle now
nums=[p[core.tail_at(p,x.start,x.end)-9] for x in us if core.tail_at(p,x.start,x.end)>=0]
nz=[n for n in nums if n]; assert len(nz)==len(set(nz)), 'dups remain'
frame=zstandard.ZstdCompressor(level=19).compress(bytes(p))
out=bytearray(raw[:0x124])+frame
struct.pack_into('<I',out,0x100,len(out)-0x104)
struct.pack_into('<I',out,0x108,len(frame))
struct.pack_into('<I',out,0x10C,fs.fnv1_32(bytes(p)))
struct.pack_into('<I',out,8,fs.fnv1_32(bytes(out[32:256])))
open('out/Auto','wb').write(out)
