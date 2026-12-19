"""Check generated bindings and measure the Silver Gauntlets regression on the stage."""
from audit_accents import *
dest=work/(work/'latest.txt').read_text().strip()
roots[-1]=dest/'Mods/romfs'
with (work/'romfs.csv').open(encoding='utf-8-sig') as f:
    paths=[Path(r['Path']).relative_to('romfs') for r in csv.DictReader(f)
           if r['Action'].endswith('handle mask') and r['Path'].endswith('.bfres.zst')]
def check(rel):
    raw=decode(resolve(roots,rel).read_bytes())
    T=textures(raw)
    p=Path(str(rel).replace('.bfres.','.matb.'))
    mats=B.matb_parse(decode(resolve(roots,p).read_bytes()))['mats']
    for m in mats:
        if not text(m['name']).startswith(('Mat_Wep','Mat_Acc')):continue
        assert b'ColorMask' in m['shader'] and b'ChangeColorR0' in [n for n,_,_ in m['params']],rel
        [name]=[text(e[4:]) for e in m['texs'] if B.I(e,0)==0xc06202d8]
        assert name in T and name.endswith('_CM')
    if rel.name=='W5_004.bfres.zst':
        [r]=inspect(rel)
        print('Silver Gauntlets',r,flush=True)
        assert r[8] and r[10]>7000 and r[12]<30
assert any(r.name=='W5_004.bfres.zst' for r in paths)
for p in paths:check(p)
print(len(paths),'verified new weapon and shield bindings')
