"""Seat Kalla's gameplay braids on CD_x07. Preserve the shared hairstyle."""
from pathlib import Path
import csv
import json
import shutil
import struct
import tempfile
import sys
import zlib

import numpy as np
from braids import mv, path, ancestor, native, zstandard
from common import work, build, game, decode, sha
from divine import B, armour

SRC, DST = 'HR_007', 'HR_x07'
oc = game / 'ObeliskChamber-0.2.0'


def smooth(x):
    t = np.clip(x, 0, 1)
    return t*t*(3-2*t)


def fit(raw):
    data = bytearray(raw)
    slots = armour.slots(raw)
    assert slots[0] == 'Jnt_C_Spine2'
    braid = np.array(['__Hl_' in n or '__Hr_' in n for n in slots])
    shapes = B.bfres_shapes(raw)
    assert len(shapes) == 3
    for j, (name, p, _, _, a) in enumerate(shapes):
        stride = a['_p0'][1].strides[0]
        size = 2 if j == 2 else 4
        # Locate the complete interleaved buffer and verify each attribute.
        import bfresw as bf
        v = bf.Q(raw, bf.Q(raw, bf.Q(raw, 0x28)+0x28)+0x60*j+0x10)
        start = bf.Q(raw, bf.Q(raw, 0xb0)+8) + bf.I(raw, v+0x48)
        buf = np.ndarray((len(p), stride), 'u1', data, start)
        def view(key, width):
            ref = a[key][1]
            field = buf[:, stride-ref.shape[1]:][:, :width]
            assert np.array_equal(field, ref[:, :width])
            return field
        pos = view('_p0', 12).view('<f4')
        ix = view('_i0', size)
        w = view('_w0', size*4).view('<f4')
        assert np.array_equal(pos, p) and np.allclose(w.sum(1), 1, atol=.0001)
        # Fade the hair simulation into the plate's joint, keeping the
        # crown and the roots untouched. Include the ties and shadow.
        x, y, z = p.T
        follow = smooth((1.337-y)/.077)
        affected = (follow > 0) & (z > .075) & (braid[ix]*w).any(1)
        assert affected.any() and np.all(abs(x[affected]) < .16)
        pos[affected, 2] -= (smooth((1.29-y)/.075) *
                             np.clip((z-.135)*.79, 0, .031))[affected]
        # Clear the sloping upper lip of the left gold petal.
        relief = .0045 * np.exp(-((y-1.247)/.015)**2) * (x > 0)
        pos[affected, 2] += relief[affected]
        for k in np.flatnonzero(affected):
            weights = np.bincount(ix[k], w[k], minlength=len(slots))
            weights *= 1-follow[k]
            weights[0] += follow[k]
            ids = np.argsort(-weights)[:size]
            ix[k] = ids
            w[k] = weights[ids]/weights[ids].sum()
        assert np.allclose(w.sum(1), 1, atol=.0001)
        tip = (y < 1.24) & (z > .12)
        if j != 1:
            assert tip.any() and (ix[tip, 0] == 0).all() and (w[tip, 0] == 1).all()
        print(name, int(affected.sum()), 'adjusted,', int(tip.sum()), 'tip vertices')
    mv.rename(data, SRC.encode(), DST.encode())
    assert SRC.encode() not in data
    assert len(B.bfres_shapes(data)) == len(shapes)
    return bytes(data)


def payload():
    from battle_fit12 import bindings
    rel, table, _ = bindings()
    def source(ext):
        assert not (native/path(SRC, ext)).exists()
        return decode(ancestor(path(SRC, ext)).read_bytes())
    mat = source('matb')
    offset = mat.index(struct.pack('<I', zlib.crc32(SRC.encode())))
    mv.LO[SRC] = struct.unpack_from('<I', mat, offset-4)[0]
    mv.SRCNAME[DST] = SRC
    key = mv.texkey(SRC)
    assert mat.count(key) == mat.count(SRC.encode()) == 3
    new = mat.replace(key, mv.texkey(DST)).replace(SRC.encode()+b'_', DST.encode()+b'_')
    assert SRC.encode() not in new
    pack = zstandard.ZstdCompressor(level=8).compress
    return {rel: table, path(DST, 'bfres'): pack(fit(source('bfres'))), path(DST, 'matb'): pack(new)}


def stage():
    from battle import IsFile, values
    latest = work/'latest.txt'
    old = work/latest.read_text().strip()
    assert old.resolve().parent == work.resolve()
    files = payload()
    if (old/'Mods'/path(DST, 'bfres')).exists():
        assert all((old/'Mods'/k).read_bytes() == b for k,b in files.items())
        return
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper() == build
    rel = 'romfs/GameData/AssetTable.bin'
    raw = (old/'Mods'/rel).read_bytes()
    assert raw == (oc/'mods/Mods'/rel).read_bytes()
    a,b = IsFile(raw), IsFile(files[rel])
    delta = [(r[1], i, y) for (_,r),(_,s) in zip(values(a,0),values(b,0),strict=True)
             for i,(x,y) in enumerate(zip(r,s,strict=True)) if x != y]
    assert delta == [('CD_x07', 4, DST)], delta
    assert values(a,1) == values(b,1)
    for k in files.keys()-{rel}:
        assert not any(p.exists() for p in (ancestor(k),native/k,oc/'mods/Mods'/k,old/'Mods'/k))
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    dest = Path(tempfile.mkdtemp(prefix='kalla-braid-', dir=work))
    print('Staging', dest, flush=True)
    for n in ('latest.txt','manifest.csv','romfs.csv'):
        shutil.copy2(work/n,dest/('before-'+n))
    for n in ('Candidates','Mods','Divine Glow Follows Colors','Outfit Unlock'):
        shutil.copytree(old/n,dest/n)
    for k,content in files.items():
        p = dest/'Mods'/k
        if k == rel:
            shutil.copy2(p, dest/'before-braids.bin')
            [row] = [r for r in rows if r[:2] == ['Mods', k]]
            assert row[-1] == sha(raw)
            row[-1] = sha(content)
        else:
            rows.append(['Mods',k,'Kalla battle braids','-','-','-',sha(decode(content))])
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(content)
        assert p.read_bytes() == content
    with (dest/'braid-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(rows)
    shutil.copy2(dest/'braid-romfs.csv',work/'romfs.csv')
    latest.write_text(dest.name+'\n')


if __name__ == '__main__':
    if '--review' in sys.argv:
        out = work/'kalla-braid'
        out.mkdir(exist_ok=True)
        raw = decode(payload()[path(DST, 'bfres')])
        for j, (_, p, uv, f, a) in enumerate(B.bfres_shapes(raw)[:2]):
            np.savez(out/f'HR{j}.npz', p=p, f=f, uv=uv, slots=armour.slots(raw),
                     **{k: v for k, (_, v) in a.items()})
    else:
        stage()
