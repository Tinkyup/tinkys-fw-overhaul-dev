"""Compare the compressed battle metal to CD_007's necklace under neutral light."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'native12'))
from audit_accents import texture, textures
from divine import B, armour, decode, path, read, work

mods = work / (work / 'latest.txt').read_text().strip() / 'Mods'
default = read(mods, path('007', 'bfres'))
battle = decode(Path(sys.argv[1]).read_bytes())


def samples(data, name):
    bc = texture(textures(data)[name])
    _, p, uv, f, _ = B.bfres_shapes(data)[1]
    x, y = (uv * bc.shape[1::-1]).astype(int).T
    return p, f, bc[y % bc.shape[0], x % bc.shape[1]].astype(float)


p, f, colors = samples(default, 'CD_007_BC')
beads = f[np.isin(armour.parts(p, f), [3508, 4744])]
gold = np.median(colors[np.unique(beads)], axis=0)
print('CD_007 necklace', gold)
p, f, colors = samples(battle, 'CD_x07_BC')
end = len(f) - 1792 - 596
for part, faces in [
        ('neckline', f[end:end+596]),
        ('cape', f[end-1856:end-31]),
        ('upper band', f[end-1856-1420:end-1856-1420+568]),
        ('cuff', f[end-1856-852:end-1856-18])]:
    col = colors[np.unique(faces)]
    # Unmasked carved metal. Compare the light faces, leaving room for shadows.
    warm = col[(col[:, 0] > col[:, 1] + 12) & (col[:, 1] > col[:, 2] + 14)]
    lit = np.percentile(warm, 85, axis=0)
    print(part, len(warm), 'gold samples, lit RGB', lit.round(1))
    assert len(warm) > 30 and abs(lit-gold).max() <= 12, part
