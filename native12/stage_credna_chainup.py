"""Stage Credna's raised back chain (owner 2026-12-23 19:18Z "move up the back accessory a bit they can be tucked under
the hood but dont clip with the armor plates") on top of the live stage, as a new stage folder. The chain: deliver195/
native12/credna-up/up.py on Credna.blend (port.sh), then export_game.py --credna and battle_fit12 atlas/pack/check for
x06 (credna-chain/export.sh). Only Mods/romfs/Character/CD/x06/CD_x06.bfres.zst changes; every other file of the stage is
copied byte for byte. Unlike stage_credna_plate.py this does NOT write latest.txt, romfs.csv or manifest.csv: the new
romfs ledger is left in the stage as preview-romfs.csv. Stops unless latest.txt names the expected stage, the staged
CD_x06 is the backed-up pack (credna-up/before/CD_x06.bfres.zst.fit) with clearance.py, and only the dress shape (which
holds the robe and its chain) changes. argv: expected live stage name, optional stage name prefix (default credna-chainup)."""
import csv,json,shutil,sys,tempfile
from pathlib import Path
import numpy as np,zstandard
from common import game,build,decode,sha,work
from clearance import expected
import armour as A
from stage_credna_plate import robe,others,REL,MATB,fit

bak=work/'credna-up/before'

def main(live):
    if not __debug__:raise RuntimeError('Enable assertions')
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    old=work/(work/'latest.txt').read_text().strip()
    assert old.name==live,(old.name,live)
    prev=decode((old/REL).read_bytes())
    assert decode((fit/'CD_x06.matb.zst').read_bytes())==decode((old/MATB).read_bytes()),'material changed'
    assert expected(old/'Mods','x06',decode((bak/'CD_x06.bfres.zst.fit').read_bytes()))==prev,'staged CD_x06 is not the backed-up build'
    new=expected(old/'Mods','x06',decode((fit/'CD_x06.bfres.zst').read_bytes()))
    assert new!=prev,'nothing changed'
    a,b=robe(prev),robe(new);assert a.shape==b.shape
    k=('CD_x06_Add','CD_x06_Body','CD_x06_PartsA','CD_x06_Keep')
    assert others(prev,k)==others(new,k),'a shape other than the dress changed'
    d=np.linalg.norm(a-b,axis=1);print('dress LOD0 vertices moved',int((d>1e-6).sum()),'of',len(a),'max %.4f m'%d.max())
    raw=zstandard.ZstdCompressor(level=8).compress(new);assert decode(raw)==new
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit=[r for r in rows[1:] if '/'.join(r[:2])==REL]
    assert len(hit)==1 and hit[0][-1]==sha(prev)
    hit[0][-1]=sha(new)
    stage=Path(tempfile.mkdtemp(prefix=(sys.argv[2] if len(sys.argv)>2 else 'credna-chainup')+'-',dir=work))
    print('Stage',stage,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,stage/('before-'+name))
    shutil.copytree(oc/'save',stage/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):shutil.copytree(old/name,stage/name)
    if (old/'before-jobintro').is_dir():shutil.copytree(old/'before-jobintro',stage/'before-jobintro')
    (stage/REL).write_bytes(raw);assert (stage/REL).read_bytes()==raw
    sa={p.relative_to(old).as_posix() for p in (old/'Mods').rglob('*') if p.is_file()}
    sb={p.relative_to(stage).as_posix() for p in (stage/'Mods').rglob('*') if p.is_file()}
    assert sa==sb
    changed=[q for q in sorted(sb) if (old/q).read_bytes()!=(stage/q).read_bytes()]
    assert changed==[REL],changed
    with (stage/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    print('CD_x06 decoded sha256',sha(new),'; on top of',old.name,'; latest.txt, romfs.csv and manifest.csv untouched',flush=True)

if __name__=='__main__':main(sys.argv[1])
