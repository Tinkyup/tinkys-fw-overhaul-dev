"""Add the missing Part 3 Dagsion whereabouts to the existing Lind group."""
from lind_data import SRC, IsFile, table, key, cell, u, PID, lind_location
from pathlib import Path
import shutil
path=SRC/'GameData/Situation.bin'
bak=Path(__file__).parent/'bak_lindwhere'/path.name
bak.parent.mkdir(exist_ok=True)
if not bak.exists():shutil.copy2(path,bak)
def rows(f):
    i,t=table(f,'状況')
    return [(key(f,o),u(f,o+22),[cell(f,o,a) for a in t['fields']])
            for o in range(i['rows'],i['rows']+i['count']*t['rs'],t['rs'])]
f=IsFile(bak.read_bytes())
before=rows(f)
assert before[-1][0]==PID
lind_location(f)
out=f.encode()
h=IsFile(out)
after=rows(h)
assert after[:-1]==before and after[-1][0] is None
assert after[-1][1]>max(r[1] for r in before)
lind_location(h)
assert h.encode()==out
assert path.read_bytes() in (bak.read_bytes(),out)
path.write_bytes(out)
print(len(before),'rows retained. New child',after[-1])
