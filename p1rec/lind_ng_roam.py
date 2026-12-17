"""2.0.1 in-place equivalent of the Lind branch in orpheus_roam_code and route 9 in lind_data."""
from lind_data import HERE,SRC,PID,IsFile,table,key,cell,struct,shutil,json
import capstone
bak=HERE/'bak_lindng'
bak.mkdir(exist_ok=True)
ips,=(SRC.parent/'exefs').glob('DB93*.ips')
rel=SRC/'GameData/Reliance.bin'
for p in (ips,rel):
    if not (bak/p.name).exists():shutil.copy2(p,bak/p.name)
def scout(f):
    i,t=table(f,'スカウト')
    found={}
    for j in range(i['count']):
        o=i['rows']+j*t['rs']
        if key(f,o):pid=key(f,o)
        if pid in (PID,'PID_ソレル','PID_FW_ライラー') and f.data[o+32]==9:
            found[pid]=(o,[cell(f,o,a) for a in t['fields']])
    return found
f=IsFile((bak/rel.name).read_bytes())
rows=scout(f)
ref,expected=rows['PID_FW_ライラー']
assert expected==rows['PID_ソレル'][1]
o,prev=rows[PID]
assert prev[4:6]==[['FW_周回'],['FW_非周回']] and expected[4:6]==[[],[]]
assert prev[:4]+prev[6:]==expected[:4]+expected[6:]
for j in (40,56):
    assert ref+j+8 not in f.ptr
    del f.ptr[o+j+8]
    f.data[o+j:o+j+16]=f.data[ref+j:ref+j+16]
out=f.encode()
assert scout(IsFile(out))[PID][1]==expected
d=bytearray((bak/ips.name).read_bytes())
md=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_ARM)
pos={}
i=5
while d[i:i+4]!=b'EEOF':
    a,n=struct.unpack_from('>IH',d,i);i+=6
    assert n
    pos[a-256]=i;i+=n
def read(a):
    ins=next(md.disasm(bytes(d[pos[a]:pos[a]+4]),a))
    return (ins.mnemonic+' '+ins.op_str).strip()
A=0x17bf050
B=0x17bf144
no=0x17c6a04
shared=0x17c34f4
assert read(A-4)=='b.ne #0x17bf154' and read(A+12)=='b #0x17bf144'
assert read(shared)=='mov w8, #0xf1' and read(0x17c36b4)=='ldr w8, [sp, #0x38]'
assert read(no+4)=='mov w0, #0'
pc=[A,A+4,A+8,B,B+4,B+8,B+12]
assert list(map(read,pc))==['mov w8, #0xf1','str w8, [sp, #0x40]','add x0, sp, #0x18','add x1, sp, #0x40','bl #0x6ec820','cbnz x0, #0x1711898','b #0x17c6a04']
pages=(0x220a000-(A&~4095))>>12
words=[0x90000008|((pages&3)<<29)|((pages>>2)<<5),0xf9400108|((0xb10//8)<<10),
       0xb4000008|(((no-A-8)//4)<<5),0xb9400108|(15<<10),0x71000d1f,
       0x54000000|(((shared-B-8)//4)<<5),0x14000000|((no-B-12)//4)]
for a,w in zip(pc,words):struct.pack_into('<I',d,pos[a],w)
assert list(map(read,pc))==['adrp x8, #0x220a000','ldr x8, [x8, #0xb10]','cbz x8, #0x17c6a04','ldr w8, [x8, #0x3c]','cmp w8, #3','b.eq #0x17c34f4','b #0x17c6a04']
for p,new in ((rel,out),(ips,d)):
    assert p.read_bytes() in ((bak/p.name).read_bytes(),new)
(bak/'written.json').write_text(json.dumps([a+256 for a in pc],indent=2))
for p,new in ((rel,out),(ips,d)):p.write_bytes(new)
print('Verified shared Part 3 branch and all route 9 scout fields')
