"""Correct the existing 2.0.1 hub without replaying earlier data passes."""
from pathlib import Path
import struct, shutil, math
ns={}
exec(Path('p1rec/build_hub2.py').read_text().split('log=[]')[0],ns)
p=Path(ns['P'])
backup=Path('p1rec/bak_lindstreet')/p.name
backup.parent.mkdir(exist_ok=True)
if not backup.exists(): shutil.copy2(p,backup)
f=ns['F']=ns['IsFile'](backup.read_bytes())
g='キャラ_A1_3部'
rs,slots=ns['CH']
o,=ns['find_rows'](g,rs,'リンド_FW3')
assert ns['s'](o+32)=='PID_FW_リンド'
scripts=ns['get_scripts'](o,slots)
pos=(79.9,39.,48.5,18.)
for _,k in f.labels:
    if k.startswith('キャラ') and '3部' in k:
        _,count,b=ns['grp'](k)
        for i in range(count):
            other=b+i*rs
            if other!=o: assert math.dist(pos[:3],struct.unpack_from('<3f',f.data,other+80))>3,k
f.set_ptr(o+8,('s',g))
struct.pack_into('<4f',f.data,o+80,*pos)
out=f.encode()
ns['F']=ns['IsFile'](out)
assert ns['s'](o+8)==g and ns['get_scripts'](o,slots)==scripts
assert p.read_bytes() in (backup.read_bytes(),out)
print('Hub changed offsets', [i for i,(a,b) in enumerate(zip(backup.read_bytes(),out)) if a!=b][:25])
p.write_bytes(out)
