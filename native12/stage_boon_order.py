"""Stage the boon menu order (2026-12-28; p1rec/boon_order.py: Growth Method stands with the mod's other boons) on a copy of the latest
stage, like stage_waiting.py (new folder boonorder-*). Only Reward.bin changes; no code. Then the tests, package.py, update.py; no Set up.
argv: expected latest stage name."""
from stage_encelite import stage
from stage_nomved import listing
from common import *
import shutil,boon_order
REL='romfs/GameData/Reward.bin'
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    row,=[r for r in rows[1:] if r[:2]==['Mods',REL]]
    old_bytes=(prior/'Mods'/REL).read_bytes();assert row[-1]==sha(decode(old_bytes))
    b=boon_order.move(old_bytes);assert b!=old_bytes
    stage(expect,'boonorder-')
    new=work/(work/'latest.txt').read_text().strip()
    (new/'Mods'/REL).write_bytes(b);row[-1]=sha(decode(b))
    x,y=listing(prior/'Mods'),listing(new/'Mods')
    assert x.keys()==y.keys() and {q for q in y if x[q].read_bytes()!=y[q].read_bytes()}=={REL}
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print('Reward.bin changed',flush=True)
if __name__=='__main__':main(sys.argv[1])
