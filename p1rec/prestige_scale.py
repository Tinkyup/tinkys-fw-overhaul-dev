"""Apply the two approved multipliers after the existing Prestige data edits."""
from pathlib import Path
from shutil import copyfile
import struct
import zstandard
from pathcmd3_common import G, SK
from prestige_data import E
import msbtx

root = Path(G).parent
bak = Path(__file__).resolve().parent/'bak_prestige_scale'
bak.mkdir(exist_ok=True)
def backup(rel):
    path = root/rel
    b = bak/rel.replace('/','_')
    if not b.exists():
        copyfile(path,b)
    return path,b

path,b = backup('GameData/Skill.bin')
before,s = SK(str(b)),SK(str(path))
armor,dance = 'SID_FW_P_機械の体','SID_FW_P_特別な踊り'
eff = 'SID_[e]FW_P_特別な踊り[効果]'
rows = {entry[0]:entry for entry in E if entry[0] in (armor,dance)}
source = rows[dance][-1][0][1]
if eff not in s.rows:
    s.clone(source,eff)
for j in (0,2):
    if s.get(eff,j)!=s.get(dance,j):
        s.sptr(eff,j,s.get(dance,j))
for k,edits in [(armor,rows[armor][-1]),(eff,rows[dance][-1][0][3])]:
    assert s.get(k,19)==2
    for op,j,*args in edits:
        if op=='num':
            s.num(k,j,args[0])
        elif op=='flt':
            assert s.F[j][1]=='float'
            struct.pack_into('<f',s.K.data,s.o(k)+s.F[j][3],args[0])
        elif op=='clr':
            a=s.o(k)+s.F[j][3]
            s.K.ptr.pop(a,None)
            struct.pack_into('<Q',s.K.data,a,0)
targets = ['SID_[e]FW_P_特別な踊り['+x+']' for x in ('付与','拡散')]
for k in targets:
    old = before.get(k,120)
    assert old.count(source)==1
    new = [eff if t==source else t for t in old]
    assert s.get(k,120) in (old,new)
    if s.get(k,120)!=new:
        s.strs(k,120,new)
# The exclusion sentinel must remain last and highest. Swap only these
# two records, keeping the index and skill number of each physical slot.
pad = 'SID_[e]FW_zz_exclpad'
if list(s.rows)[-1] == eff:
    assert list(s.rows)[-2] == pad
    a,b = s.o(pad),s.o(eff)
    r = s.t['rs']
    assert a+r == b
    K = s.K
    def swap(t):
        return t+r if a<=t<b else t-r if b<=t<b+r else t
    K.data[a:b+r] = K.data[b:b+r]+K.data[a:b]
    for offset in (0x10,0x16):
        i,j=a+offset,b+offset
        K.data[i:i+2],K.data[j:j+2]=K.data[j:j+2],K.data[i:i+2]
    K.ptr={swap(t):v for t,v in K.ptr.items()}
    K.slot_order=[swap(t) for t in K.slot_order]
    for l in K.labels:
        l[0]=swap(l[0])
    K.labels.sort(key=lambda l:l[0])
tmp = path.with_suffix('.scale')
s.save(str(tmp))
out=SK(str(tmp))
def number(table,k):
    return struct.unpack_from('<H',table.K.data,table.o(k)+0x16)[0]
assert list(out.rows)[-2:]==[eff,pad]
assert all(number(before,k)==number(out,k) for k in before.rows if k and k!=pad)
nums=[number(out,k) for k in out.rows if k]
assert len(nums)==len(set(nums)) and nums[-1]==max(nums)
assert set(out.rows)-set(before.rows)=={eff}
changed={(k,j) for k in before.rows if k for j in range(len(s.F)) if before.get(k,j)!=out.get(k,j)}
assert changed=={(armor,j) for j in [81,82,92,93]}|{(k,120) for k in targets},changed
for k,idx in [(armor,[81,82]),(eff,range(75,84))]:
    for j in idx:
        assert out.get(k,j)==0 and out.get(k,j+11)==0x3fa00000
assert out.get(eff,52)==['02'] and out.get(eff,53)==1
assert all(out.get(source,j)==8 for j in range(75,84))
tmp.replace(path)
for lang,idx,width in [('USen',4,55),('CNzh',6,24)]:
    path,b=backup('Msg/'+lang+'/Skill.msbt.zst')
    m,_=msbtx.load(str(path))
    original,_=msbtx.load(str(b))
    expected=list(original.texts)
    for k,row in rows.items():
        text=row[idx]
        assert len(text.splitlines())<=3 and max(map(len,text.splitlines()))<=width
        expected[m.labels[out.get(k,2)]]=text.encode()+b'\0'
    m.texts[:]=expected
    tmp=path.with_suffix('.scale')
    tmp.write_bytes(zstandard.ZstdCompressor(level=19).compress(m.encode()))
    check=msbtx.Msbt(zstandard.ZstdDecompressor().decompress(tmp.read_bytes()))
    assert check.texts==expected and check.labels==original.labels
    tmp.replace(path)
print('Verified Prestige stats, both Dance recipients, and localized help')
