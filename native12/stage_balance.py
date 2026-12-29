"""Stage the approved balance changes (2026-12-29; p1rec/balance_pass.py) on a copy of the latest stage, the way stage_nomved_bond.py does it
(new folder balance-*). Data only, no code: Skill.bin, Item.bin, Skill.msbt in every language, Item.msbt in USen / EUen / CNzh.
Only the files that differ are replaced, so it can run again after an addition to the script (the nine arts of the corrected list: Skill.bin only).
Then the tests, package.py, update.py; no Set up for this part. argv: expected latest stage name, number of files that must change."""
from stage_encelite import stage
from stage_nomved import listing
from common import *
import shutil,subprocess,tempfile
def main(expect,count):
    prior=work/expect;src=prior/'Mods/romfs'
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]):r for r in rows[1:]}
    files=['GameData/Skill.bin','GameData/Item.bin']+sorted(p.relative_to(src).as_posix() for n in ('Skill','Item') for p in src.glob(f'Msg/*/{n}.msbt.zst'))
    assert len(files)==2+12+3,files
    def same(d):
        for n in ('Skill','Item'):assert decode((d/f'Msg/EUen/{n}.msbt.zst').read_bytes())==decode((d/f'Msg/USen/{n}.msbt.zst').read_bytes()),n
    same(src)
    with tempfile.TemporaryDirectory() as t:
        t=Path(t)
        for rel in files:(t/'romfs'/rel).parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src/rel,t/'romfs'/rel)
        run=lambda:subprocess.run([sys.executable,'-B',root/'p1rec/balance_pass.py',t/'romfs','--backup',t/'bak'],check=True)
        run();put={'romfs/'+rel:(t/'romfs'/rel).read_bytes() for rel in files}
        run();assert all((t/q).read_bytes()==b for q,b in put.items())   # the second run changes nothing
        same(t/'romfs')
    put={q:b for q,b in put.items() if b!=(prior/'Mods'/q).read_bytes()};assert len(put)==count,sorted(put)
    for rel in put:
        assert ('Mods',rel) in have,rel
        assert have['Mods',rel][-1]==sha(decode((prior/'Mods'/rel).read_bytes())),rel
    stage(expect,'balance-')
    new=work/(work/'latest.txt').read_text().strip()
    for rel,b in put.items():(new/'Mods'/rel).write_bytes(b);have['Mods',rel][-1]=sha(decode(b))
    a,b=listing(prior/'Mods'),listing(new/'Mods')
    assert a.keys()==b.keys() and {q for q in b if a[q].read_bytes()!=b[q].read_bytes()}==set(put)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files changed',flush=True)
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
