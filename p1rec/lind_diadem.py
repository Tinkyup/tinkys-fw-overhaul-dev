"""Repair explicit icon bindings after the 2.0.1 skill passes."""
from lind_data import HERE,ROOT,SRC,CROWN,HIGH,LOW,SK,shutil,sys
sys.path.insert(0,str(ROOT/'iconjob/rd'))
from crests import unsarc,textures
d,o,a,b=unsarc('/mnt/user-data/uploads/131072/romfs/Layout/Textures/Icon_Skill.arc.zst')
icons={x.name.decode():x for x in textures(bytes(d[o+a:o+b]))}
old='IconSkill_SID_再生の天冠'
new='IconBlood_SID_再生の天冠'
assert old not in icons and new in icons and any(icons[new].data)
path=SRC/'GameData/Skill.bin'
bak=HERE/'bak_linddiadem'/path.name
bak.parent.mkdir(exist_ok=True)
if not bak.exists():shutil.copy2(path,bak)
before=SK(bak)
keys={CROWN,HIGH,LOW}
assert {k for k in before.rows if k and before.get(k,154)==old}==keys
s=SK(bak)
for k in keys:s.sptr(k,154,new)
out=s.K.encode()
assert path.read_bytes() in (bak.read_bytes(),out)
stage=ROOT/'deliver195/linddiadem.bin'
stage.write_bytes(out)
after=SK(stage)
assert list(before.rows)==list(after.rows)
for k in before.rows:
    if k:
        for j in range(len(before.F)):
            assert after.get(k,j)==(new if k in keys and j==154 else before.get(k,j)),(k,j)
path.write_bytes(out)
print(len(after.rows),'skill keys verified, three icon fields changed')
