"""Stage the world map waiting lines of Nomved and Lind and the defeat / retreat voice of Nomved (2026-12-28; p1rec/waiting_lines.py) on a copy of
the latest stage, like stage_nomved.py (new folder waiting-*). GmapEvent.bin changes and 8 sound files are new; no code changes.
Then the tests, package.py, update.py; no Set up. argv: expected latest stage name."""
import shutil,tempfile
from stage_encelite import stage
from stage_nomved import listing
from common import *
import waiting_lines
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]):r for r in rows[1:]}
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        for rel in ('GameData/GmapEvent.bin','Sound/V_EN.bin','Sound/V_JP.bin'):
            (t/rel).parent.mkdir(exist_ok=True);shutil.copy2(prior/'Mods/romfs'/rel,t/rel)
        put={'romfs/'+rel:(t/rel).read_bytes() for rel in waiting_lines.write(t,old/'romfs/Sound')}
    assert len(put)==9
    for rel in put:
        if rel.endswith('GmapEvent.bin'):assert ('Mods',rel) in have
        else:assert ('Mods',rel) not in have and not (prior/'Mods'/rel).exists() and not ancestor(rel).exists() and not (native/rel).exists(),rel
    stage(expect,'waiting-')
    new=work/(work/'latest.txt').read_text().strip()
    for rel,b in put.items():
        p=new/'Mods'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        if ('Mods',rel) in have:have['Mods',rel][-1]=sha(decode(b))
        else:rows.append(['Mods',rel,'defeat voice','-','-','-',sha(decode(b))])
    a,b=listing(prior/'Mods'),listing(new/'Mods')
    assert a.keys()<=b.keys() and {q for q in b if q not in a or a[q].read_bytes()!=b[q].read_bytes()}==put.keys()
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files changed or added',flush=True)
if __name__=='__main__':main(sys.argv[1])
