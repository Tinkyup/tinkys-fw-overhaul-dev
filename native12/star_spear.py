"""Native 1.2 Star Spear. Match the material and particle palettes of CD_010x."""
import csv
import json
from pathlib import Path
import shutil
import struct
import sys
import tempfile

import zstandard
from common import ancestor, base, build, decode, game, native, sha, work
from divine import B, path, read

weapon = 'romfs/Character/W/W2_013/W2_013.matb.zst'
particles = 'romfs/Effect/Particle/MagicWP.ptcl.zst'
reference = 'romfs/Effect/Particle/SectionGodParticleAquamarine.ptcl.zst'
extra = {particles}
effect = b'W2_013_Ark_Aurora'
slots = (0x3c0, 0x3d0, 0x3e0)
end = 0xffffffff


def material(data, name):
    obj = B.matb_parse(data)
    assert B.matb_build(obj) == data
    [mat] = [m for m in obj['mats'] if B._cs(m['name']) == name]
    return obj, {p: v for p, v, _ in mat['params']}


def emitters(data, name):
    """Find the named emitter set and walk its direct siblings only."""
    assert data[:4] == b'VFXB'
    at = 0x60
    while True:
        assert data[at:at+4] == b'ESET'
        child, nxt, _, info = struct.unpack_from('<4I', data, at+8)
        key = data[at+info+16:at+info+80].split(b'\0')[0]
        if key == name:
            break
        assert nxt not in (0, end), name
        at += nxt
    limit = min(len(data), at+nxt)
    e = at+child
    while True:
        assert e < limit and data[e:e+4] == b'EMTR'
        child, nxt, _, off = struct.unpack_from('<4I', data, e+8)
        d = e+off
        assert child == end and d+0x9c0 <= limit
        assert data[d+0x99c] in (2, 3) and data[d+0x99d] == 0
        yield d
        if nxt == end:
            break
        assert nxt > 0
        e += nxt


def colors(data, start):
    return [struct.unpack_from('<3f', data, start+k) for k in slots]


def fit(out, old_mat, old_fx):
    # Keep the handle shader, original mask, 6.5 intensity and blink settings.
    _, dress = material(read(out, path('010x', 'matb')), b'Mat_Dress')
    obj, wep = material(old_mat, b'Mat_Wep')
    rgb = dress[b'EmissionColor']
    assert wep[b'EmissionIntensity'] == [6.5] and b'ChangeColorR0' in wep
    prior = struct.pack('<3f', *wep[b'EmissionColor'])
    assert old_mat.count(prior) == 1
    wep[b'EmissionColor'][:] = rgb
    mat = B.matb_build(obj)
    assert mat == old_mat.replace(prior, struct.pack('<3f', *rgb))

    # Both radial effects use a separate, slightly changing aquamarine palette.
    ref = read(out, reference)
    palettes = []
    for suffix in (b'A', b'B'):
        [d] = emitters(ref, b'Model_Legend_GodAquamarine_Radial'+suffix)
        palettes.append(colors(ref, d))
    assert palettes[0] == palettes[1]
    fx = bytearray(old_fx)
    starts = list(emitters(fx, effect))
    assert len(starts) == 4
    allowed = set()
    for d in starts:
        for k, before, hue in zip(slots, colors(old_fx, d), palettes[0], strict=True):
            # Preserve each original key's HDR peak and its fourth component.
            assert max(hue) == 1 and max(before) in (1, 5)
            struct.pack_into('<3f', fx, d+k, *(v*max(before) for v in hue))
            allowed.update(range(d+k, d+k+12))
    assert len(fx) == len(old_fx)
    assert all(old_fx[i] == fx[i] for i in range(len(fx)) if i not in allowed)
    return {weapon: mat, particles: bytes(fx)}


def expand(dest, ledger):
    out = dest/'Mods'
    stock = decode(ancestor(particles).read_bytes())
    assert not (native/particles).exists() and stock == decode((base/particles).read_bytes())
    assert sha(stock) == '1567cb71e6de8be0911f01caf7989dbcc145252b603e2ebdd5b2564fa854986a'
    mat = (out/weapon).read_bytes()
    data = fit(out, decode(mat), stock)
    assert fit(out, data[weapon], data[particles]) == data
    for rel, content in data.items():
        p = out/rel
        hits = [i for i, row in enumerate(ledger) if row[1] == rel]
        if hits:
            [i] = hits
            row = ledger[i]
            assert row[0] == 'Mods' and sha(decode(p.read_bytes())) == row[-1]
            if row[-1] == sha(content):
                continue
            assert rel == weapon
            ledger[i] = (*row[:2], 'Star Spear emission', *row[3:-1], sha(content))
        else:
            assert rel == particles and not p.exists()
            ledger.append(('Mods', rel, 'Star Spear particles', sha(stock), sha(stock), '-', sha(content)))
        backup = dest/'before-star'/rel
        if not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p if p.exists() else ancestor(rel), backup)
        assert decode(backup.read_bytes()) == (stock if rel == particles else decode(mat))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(zstandard.ZstdCompressor(level=12).compress(content))
        assert decode(p.read_bytes()) == content
    verify(out)


def verify(out):
    from battle import IsFile, values
    table = IsFile((out/'romfs/GameData/AssetTable.bin').read_bytes())
    assert any('AID_アウロラの星槍' in r[0] and r[8] == 'W2_013' for _, r in values(table, 0))
    bindings = dict(values(table, 1))
    assert 'Btl_W2_013_Ark_Aurora (Loc_TrailRoot)' in bindings['W2_013'][4]
    assert 'Model_Legend_GodAquamarine_Radial' in bindings['CD_010x'][4]
    m = decode((out/weapon).read_bytes())
    fx = decode((out/particles).read_bytes())
    assert fit(out, m, decode(ancestor(particles).read_bytes())) == {weapon: m, particles: fx}
    _, params = material(m, b'Mat_Wep')
    print('Star Spear', params[b'EmissionColor'], 'intensity', params[b'EmissionIntensity'],
          '4 emitters, 12 aquamarine keys verified', flush=True)


def stage():
    latest = work/'latest.txt'
    old = work/latest.read_text().strip()
    assert old.resolve().parent == work.resolve()
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:
        header, *rows = csv.reader(f)
    if (old/'Mods'/particles).exists():
        verify(old/'Mods')
        print('Already staged', old)
        return
    oc = game/'ObeliskChamber-0.2.0'
    assert json.loads((oc/'build/done.json').read_text())['main_build_id'].upper() == build
    assert (old/'Mods'/weapon).read_bytes() == (oc/'mods/Mods'/weapon).read_bytes()
    assert not (oc/'mods/Mods'/particles).exists()
    dest = Path(tempfile.mkdtemp(prefix='star-spear-', dir=work))
    print('Stage', dest, flush=True)
    for name in ('latest.txt','manifest.csv','romfs.csv','layers.csv'):
        shutil.copy2(work/name, dest/('before-'+name))
    for name in ('Candidates', 'Mods', 'Divine Glow Follows Colors', 'Outfit Unlock'):
        shutil.copytree(old/name, dest/name)
    ledger = list(map(tuple, rows))
    expand(dest, ledger)
    with (dest/'star-romfs.csv').open('w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerows([header, *ledger])
    shutil.copy2(dest/'star-romfs.csv', work/'romfs.csv')
    latest.write_text(dest.name+'\n')
    print('Previous stage', old.name)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable validation assertions')
    if sys.argv[1:] == ['--live']:
        verify(game/'ObeliskChamber-0.2.0/mods/Mods')
    elif sys.argv[1:] == ['--stage']:
        stage()
    else:
        verify(work/(work/'latest.txt').read_text().strip()/'Mods')
