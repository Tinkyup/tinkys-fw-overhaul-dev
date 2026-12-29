"""Stage the voice files of Nomved's dragon form (2026-12-28; p1rec/nomved_dragon_voice.py) on a copy of the latest stage, like
stage_waiting.py (new folder nomvoice-*). 120 new sound files, nothing else; no code. Then the tests, package.py, update.py; no Set up.
argv: expected latest stage name."""
from stage_encelite import stage
from stage_nomved import listing
from common import *
import shutil,nomved_dragon_voice
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]) for r in rows[1:]}
    put={'romfs/Sound/'+rel:b for rel,b in nomved_dragon_voice.build(prior/'Mods/romfs/Sound',old/'romfs/Sound').items()}
    for rel in put:assert ('Mods',rel) not in have and not ancestor(rel).exists() and not (native/rel).exists(),rel
    stage(expect,'nomvoice-')
    new=work/(work/'latest.txt').read_text().strip()
    for rel,b in put.items():
        p=new/'Mods'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        rows.append(['Mods',rel,'dragon voice','-','-','-',sha(decode(b))])
    x,y=listing(prior/'Mods'),listing(new/'Mods')
    assert x.keys()|put.keys()==y.keys() and not x.keys()&put.keys() and all(x[q].read_bytes()==y[q].read_bytes() for q in x)
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files added',flush=True)
if __name__=='__main__':main(sys.argv[1])
