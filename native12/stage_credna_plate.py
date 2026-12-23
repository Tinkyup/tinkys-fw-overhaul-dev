"""Stage Credna's back plate and skirt panel fixes (owner 2026-12-23 15:19Z "there is slight clipping of the back plate
into the hood"; skirt request relayed 15:20Z "can you make this pattern not look stretched and messy") on top of the live
stage. The plate: deliver195/native12/credna-plate/port.py, norm.py, anchor.py on Credna.blend, then export_game.py
--credna and battle_fit12 atlas/pack/check for x06. The skirt: clearance.py keeps the rear centre panel of the x06 train
off the shins. Only Mods/romfs/Character/CD/x06/CD_x06.bfres.zst changes (its material must stay the same); every
other file of the stage is copied byte for byte. Stops unless latest.txt names the expected stage, the staged CD_x06
is the backed-up pack fitted by the backed-up clearance.py (deliver195/native12/credna-plate/before), only the Dress
and Keep shapes change, and the Keep shape is exactly the old pack with the new clearance.py. Idempotent.
argv: expected stage name."""
import csv,json,shutil,sys,tempfile
from pathlib import Path
import numpy as np,zstandard
from common import game,build,decode,sha,work
from clearance import expected
import armour as A

REL='Mods/romfs/Character/CD/x06/CD_x06.bfres.zst'
MATB='Mods/romfs/Character/CD/x06/CD_x06.matb.zst'
fit=work/'battle12';bak=work/'credna-plate/before'

def robe(d):
    """LOD0 vertices of the dress shape (the lower levels are re-decimated from the moved mesh)."""
    s=A.bfres_shapes(d);i=next(j for j,x in enumerate(s) if '_Dress__' in x[0])
    return s[i][1][:A.I(d,A.Q(d,A.sh(d,i)+24)+56+48)].astype(float)

def others(d,keep=('CD_x06_Add','CD_x06_Body','CD_x06_PartsA')):
    return {x[0]:(x[1].tobytes(),x[2].tobytes(),x[3].tobytes(),tuple((n,v[1].tobytes()) for n,v in sorted(x[4].items()))) for x in A.bfres_shapes(d) if x[0].startswith(keep)}

def old_expected(out,raw):
    import importlib.util
    s=importlib.util.spec_from_file_location('clearance_before',bak/'clearance.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m.expected(out,'x06',raw)

def main(live):
    if not __debug__:raise RuntimeError('Enable assertions')
    oc=game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper()==build
    latest=work/'latest.txt';old=work/latest.read_text().strip()
    assert old.name==live,(old.name,live)
    prev=decode((old/REL).read_bytes())
    assert decode((fit/'CD_x06.matb.zst').read_bytes())==decode((old/MATB).read_bytes()),'material changed'
    new=expected(old/'Mods','x06',decode((fit/'CD_x06.bfres.zst').read_bytes()))
    if new==prev:print('Already staged',old);return
    old_raw=decode((bak/'CD_x06.bfres.zst').read_bytes())
    assert old_expected(old/'Mods',old_raw)==prev,'staged CD_x06 is not the backed-up build'
    a,b=robe(prev),robe(new);assert a.shape==b.shape
    assert others(prev)==others(new),'a shape other than the dress and train changed'
    k=('CD_x06_Keep',)
    assert others(expected(old/'Mods','x06',old_raw),k)==others(new,k),'the train is not the old pack with the new clearance'
    assert others(prev,k)!=others(new,k),'train unchanged'
    moved=np.linalg.norm(a-b,axis=1)>1e-6
    print('robe LOD0 vertices moved',int(moved.sum()),'of',len(a),'max %.4f m'%np.linalg.norm(a-b,axis=1).max())
    raw=zstandard.ZstdCompressor(level=8).compress(new);assert decode(raw)==new
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit=[r for r in rows[1:] if '/'.join(r[:2])==REL]
    assert len(hit)==1 and hit[0][2]=='divine battle outfit' and hit[0][-1]==sha(prev)
    hit[0][-1]=sha(new)
    stage=Path(tempfile.mkdtemp(prefix='credna-plate-',dir=work))
    print('Stage',stage,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv'):shutil.copy2(work/name,stage/('before-'+name))
    shutil.copytree(oc/'save',stage/'before-save')
    for name in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):shutil.copytree(old/name,stage/name)
    if (old/'before-jobintro').is_dir():shutil.copytree(old/'before-jobintro',stage/'before-jobintro')
    (stage/REL).write_bytes(raw);assert (stage/REL).read_bytes()==raw
    a={p.relative_to(old).as_posix() for p in (old/'Mods').rglob('*') if p.is_file()}
    b={p.relative_to(stage).as_posix() for p in (stage/'Mods').rglob('*') if p.is_file()}
    assert a==b
    changed=[q for q in sorted(b) if (old/q).read_bytes()!=(stage/q).read_bytes()]
    assert changed==[REL],changed
    with (stage/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(stage/'preview-romfs.csv',work/'romfs.csv')
    latest.write_text(stage.name+'\n')
    print('CD_x06 decoded sha256',sha(new),'; previous stage',old.name,flush=True)

if __name__=='__main__':main(sys.argv[1])
