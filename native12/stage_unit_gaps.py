"""Stage the fixes of the unit audit (2026-12-28; p1rec/unit_gaps.py) on a copy of the latest stage, like stage_nomved.py (new folder
unitgaps-*): tables, texts (EUen = USen), voice files, index and cues. Every other file stays as it is. Run relocate.py afterwards
(link_voice.py changes the Mods IPS), then the tests, package.py, update.py, setup_live.py. argv: expected latest stage name."""
import shutil,tempfile
from stage_encelite import stage
from stage_nomved import listing
from common import *
import unit_gaps
def main(expect):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    have={(r[0],r[1]):r for r in rows[1:]}
    with tempfile.TemporaryDirectory() as t:      # on the container's own disk: many small rewrites
        top=Path(t)/'romfs'
        for d in ('GameData','Msg/USen','Msg/CNzh'):shutil.copytree(prior/'Mods/romfs'/d,top/d)
        for p in listing(prior/'Mods/romfs/Sound').values():      # tables; the clips only have to be there
            q=top/p.relative_to(prior/'Mods/romfs');q.parent.mkdir(parents=True,exist_ok=True)
            if p.suffix in ('.opus','.lips'):q.touch()
            else:shutil.copy2(p,q)
        put={}
        for rel in unit_gaps.build(top,native/'romfs',[prior/'Mods/romfs',old/'romfs',base/'romfs']):
            q=prior/'Mods/romfs'/rel;b=(top/rel).read_bytes();assert b,rel
            if q.is_file() and q.read_bytes()==b:continue
            if not q.is_file() and rel.startswith(('GameData/','Msg/')):
                src=native/'romfs'/rel
                if not src.is_file():src=ancestor('romfs/'+rel)
                if decode(src.read_bytes())==decode(b):continue      # looked at, not changed
            put['romfs/'+rel]=b
            if rel.startswith('Msg/USen/'):
                uk=rel.replace('USen','EUen');assert decode((prior/'Mods/romfs'/uk).read_bytes())==decode(q.read_bytes()),uk
                put['romfs/'+uk]=b
    for rel in put:
        if ('Mods',rel) not in have:
            assert not (prior/'Mods'/rel).exists(),rel
            if not rel.endswith(('GameData/GmapEvent_P2.bin','GameData/Tutorial_P2.bin')):assert rel.endswith(('.opus','.lips')) and not ancestor(rel).exists() and not (native/rel).exists(),rel
    stage(expect,'unitgaps-')
    new=work/(work/'latest.txt').read_text().strip()
    for rel,b in put.items():
        p=new/'Mods'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        if ('Mods',rel) in have:have['Mods',rel][-1]=sha(decode(b))
        elif rel.endswith('.bin'):rows.append(['Mods',rel,'unit audit: compose native P2','-',sha((native/rel).read_bytes()),'-',sha(b)])
        else:rows.append(['Mods',rel,'reaction clip at a listed name','-','-','-',sha(decode(b))])
    a,b=listing(prior/'Mods'),listing(new/'Mods')
    differ={q for q in b if q not in a or a[q].read_bytes()!=b[q].read_bytes()}
    assert a.keys()<=b.keys() and differ==put.keys(),differ^put.keys()
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print(len(put),'files changed or added',flush=True)
if __name__=='__main__':main(sys.argv[1])
