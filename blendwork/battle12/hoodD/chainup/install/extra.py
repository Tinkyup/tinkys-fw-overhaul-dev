import csv
from pathlib import Path
mods=Path("/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods")
m={r['File'] for r in csv.DictReader(open('/home/claude/deliver195/native12/manifest.csv',encoding='utf-8-sig'))}
f={str(p.relative_to(mods)) for p in mods.rglob('*') if p.is_file()}
for p in sorted(f-m): q=mods/p; print('EXTRA',p,q.stat().st_size,q.stat().st_mtime)
print('MISSING',sorted(m-f))
