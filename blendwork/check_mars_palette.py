"""Check the packed study's Blade masks and waist inlays after ASTC encoding."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'native12'))
from audit_accents import texture, textures
from divine import B, decode, path, read, work

data = decode(Path(sys.argv[1]).read_bytes())
mods = work / (work / 'latest.txt').read_text().strip() / 'Mods'
dress = B.matb_parse(read(mods, path('x04', 'matb'))[:-56])['mats'][1]
assert dress['shader'] == b'Dress_ColorMaskEM'
assert b'CD_x04_CM' in [B._cs(e[4:]) for e in dress['texs']]
tiles = textures(data)
bc, cm, em = (texture(tiles['CD_x04_' + k]) for k in ('BC', 'CM', 'EM'))
_, p, uv, faces, _ = B.bfres_shapes(data)[1]
x, y, z = p[faces].mean(1).T
u, v = uv[faces].mean(1).T
h, w = cm.shape[:2]
samples = cm[(v*h).astype(int) % h, (u*w).astype(int) % w]
shoulder = (y > 1.4) & (x < 0) & (v > .5)
bracer = (x < -.36) & (y < 1.4) & (v > .5)
assert (samples[shoulder, 1] > 127).sum() > 700
assert (samples[bracer, 1] > 127).sum() > 900
assert (samples[bracer, 0] > 127).sum() > 200
assert samples[(v < .5) | (y < 1.015)].max() < 32 and samples[-3200:].max() < 32
# Isolate the class plates from the lowered bracer and the new front panels.
hips = (abs(x) < .35) & (abs(x) > .09) & (y > .7) & (y < 1.2) & (v > .5)
hips[-3200:] = False
im = Image.new('1', (w, h))
draw = ImageDraw.Draw(im)
for face in (uv[faces[hips]] * [w, h]).tolist():
    draw.polygon([tuple(pt) for pt in face], 1)
lit = np.asarray(im) & (em.max(2) > 25)
red = (bc[:, :, 0] > 140) & (bc[:, :, 1] < 100) & (bc[:, :, 2] < 120)
assert lit.sum() > 500 and not (lit & red).any(), (lit.sum(), (lit & red).sum())
print('Blade arm masks and', lit.sum(), 'warm waist texels passed')
