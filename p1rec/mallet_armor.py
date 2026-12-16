"""Add Hammer effectiveness to Credna's Mallet, preserving all existing equip skills."""
from pathlib import Path
from shutil import copyfile
import struct
import zstandard
from pathcmd3_common import G, SK
import msbtx

root = Path(G).parent
bak = Path(__file__).resolve().parent/'bak_mallet_armor'
bak.mkdir(exist_ok=True)
def backup(rel):
    p = root/rel
    b = bak/rel.replace('/','_')
    if not b.exists():
        copyfile(p,b)
    return p,b

path,b = backup('GameData/Item.bin')
before,s = SK(str(b)),SK(str(path))
assert s.F[52][:3] == ('装備スキル','data[]',16)
skill = 'SID_重装特効'
assert skill in s.get('IID_ハンマー',52)
keys = ['IID_クレールの大槌'+suffix for suffix in ('','＋１','＋２','＋３')]
for k in keys:
    old=before.get(k,52)
    assert old==['SID_斧スキル','SID_冥魔有効']
    assert s.get(k,52) in (old, old+[skill])
    if s.get(k,52)==old:
        s.strs(k,52,old+[skill])
tmp=path.with_suffix('.check')
s.save(str(tmp))
out=SK(str(tmp))
assert list(out.rows)==list(before.rows)
assert {(k,j) for k in out.rows if k for j in range(len(s.F)) if out.get(k,j)!=before.get(k,j)}=={(k,52) for k in keys}
for k in keys:
    assert out.get(k,52)==before.get(k,52)+[skill]
    assert struct.unpack_from('<HH',out.K.data,out.o(k)+out.F[52][3])==(3,16)
tmp.replace(path)

for lang,width,lines in [
    ('USen',55,['A Supreme Arc with strong magic. Effective against\narmored foes. Allows use of the Flame Ring combat art.',
                'A Supreme Arc with strong magic. Effective against\narmored foes. Allows use of the Flame Ring combat art\nand restores some HP to unit after use.']),
    ('CNzh',24,['蕴涵着强大魔力的至高之圣刻。对重装有效。\n可使用战技“炎环”。',
                '蕴涵着强大魔力的至高之圣刻。对重装有效。\n可使用战技“炎环”。\n使用“炎环”后，自身中幅度回复HP。'])]:
    path,b=backup('Msg/'+lang+'/Item.msbt.zst')
    m,_=msbtx.load(str(path))
    orig,_=msbtx.load(str(b))
    expected=list(orig.texts)
    for n,line in enumerate(lines,1):
        assert len(line.splitlines())<=3 and max(map(len,line.splitlines()))<=width
        i=m.labels['MIID_H_ClaireHammer'+str(n)]
        expected[i]=line.encode()+b'\0'
        m.texts[i]=expected[i]
    assert m.texts==expected
    tmp=path.with_suffix('.check')
    tmp.write_bytes(zstandard.ZstdCompressor(level=19).compress(m.encode()))
    check=msbtx.Msbt(zstandard.ZstdDecompressor().decompress(tmp.read_bytes()))
    assert check.texts==expected and check.labels==orig.labels
    tmp.replace(path)
print('Verified four Mallet rows and two help messages in each locale')
