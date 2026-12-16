"""Supply missing magic critical clips on the weapon sets used by dw_cast."""
from pathlib import Path
import re
import shutil
from pathcmd3_common import G, SK

path = Path(G)/'AnimSet.bin'
backup = Path(__file__).resolve().parent/'bak_dwcritical'/path.name
backup.parent.mkdir(exist_ok=True)
if not backup.exists():
    shutil.copyfile(path, backup)
before, current = SK(str(backup)), SK(str(path))
fields = [f[0] for f in current.F]
critical = fields.index('AttackMC')
cast = fields.index('AttackM2')
expected = {}
for row in current.rows:
    if not re.fullmatch(r'AB_(999|998|384)[MF][AGC]_W[1-5]', row):
        continue
    name = current.get(row, cast) or ''
    if not re.fullmatch(r'AB_999[MF][AGC]_W6_AttackM1', name):
        continue
    if before.get(row, critical) not in (None, '', 'null'):
        continue
    src = name.removesuffix('_AttackM1')
    assert current.get(src, critical) == '&'
    target = src + '_AttackMC'
    expected[row] = target
    if current.get(row, critical) != target:
        current.sptr(row, critical, target)
assert expected
assert list(before.rows) == list(current.rows)
for row in current.rows:
    for idx in range(len(fields)):
        value = expected[row] if idx == critical and row in expected else before.get(row, idx)
        assert current.get(row, idx) == value, (row, fields[idx])
current.save(str(path))
print('Filled magic critical slots:', len(expected), sorted(set(expected.values())))
