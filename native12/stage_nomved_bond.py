"""Stage Father's Blessing and Nomved's own icons (2026-12-29; p1rec/nomved_ninae.py, iconjob/rd/nomved.py) on a copy of the latest stage, the way
stage_nomved.py does it (new folder nombond-*). Six data files, no code: Skill.bin, Person.bin, Skill.msbt in USen / EUen / CNzh, Icon_System.arc.
Then the tests, package.py, update.py; no Set up for this part. argv: expected latest stage name."""
from stage_encelite import stage
from stage_nomved import listing
from common import *
import shutil,subprocess,tempfile
sys.path.insert(0,str(root/'p1rec'))
from nomved_ninae import FILES
UK={'Msg/EUen/Skill.msbt.zst':'Msg/USen/Skill.msbt.zst'}
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]):r for r in rows[1:]}
    with tempfile.TemporaryDirectory() as t:
        t=Path(t);src=prior/'Mods/romfs'
        assert decode((src/'Msg/EUen/Skill.msbt.zst').read_bytes())==decode((src/'Msg/USen/Skill.msbt.zst').read_bytes())
        for rel in FILES:(t/'romfs'/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src/rel,t/'romfs'/rel)
        for _ in range(2):subprocess.run([sys.executable,'-B',root/'p1rec/nomved_ninae.py',t/'romfs','--backup',t/'bak'],check=True)   # the second run changes nothing
        put={'romfs/'+rel:(t/'romfs'/rel).read_bytes() for rel in FILES}
        put|={'romfs/'+uk:put['romfs/'+us] for uk,us in UK.items()}
    for rel in put:assert ('Mods',rel) in have,rel
    stage(expect,'nombond-')
    new=work/(work/'latest.txt').read_text().strip()
    for rel,b in put.items():(new/'Mods'/rel).write_bytes(b);have['Mods',rel][-1]=sha(decode(b))
    a,b=listing(prior/'Mods'),listing(new/'Mods')
    assert a.keys()==b.keys() and {q for q in b if a[q].read_bytes()!=b[q].read_bytes()}==set(put)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files changed',flush=True)
if __name__=='__main__':main(sys.argv[1])
