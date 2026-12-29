"""World map waiting lines of Nomved and Lind, defeat / retreat voice of Nomved (owner, 2026-12-28: "Make sure every area a recruitable character
should have is covered (combat, hub life, etc)"; found with native12/unit_audit.py of the recruit audit).
usage: waiting_lines.py <romfs of the mod> <Sound folder of update 131072>. Changes GmapEvent.bin, adds sound files. Runs once per tree.

- Both have their Gmap_Wait texts, but GmapEvent 待機会話 has no row that names them. One parent row per voice code, one child row per text. Child
  row: text +32, u8 chance +40, u8 priority chance +41, u16 condition +42. The game's own values: plain lines 20 / 0 / 0; hot place
  0 / 50 / 0x14; rough ground 0 / 50 / 2; enemies near 0 / 100 / 0x40 (meaning read off the game's lines with that value, not traced in code).
- MID_DIE_Nom0_01 and MID_RETREAT_Nom0_01 are named in V_EN / V_JP.bin but have no file, and a named clip without a file is played instead of
  the reaction (0x115a770, 131072): silent. They get his own reactions Despair (23) and Sorrow (14), byte for byte,
  with lip-sync. Lind has the game's own recordings of both; they stay."""
import sys, struct
from pathlib import Path
from nomved_data import Table, IsFile
from nomved_voice import index
PLAIN = (20, 0, 0); TEXT = 'MID_Gmap_Fix_%s_%s_%s_001'
LINES = {'Nom': [('Normal', 'm0%d' % n, PLAIN) for n in range(1, 6)] + [('Condition01', 'm01', (0, 50, 0x14)), ('Condition05', 'm01', (0, 50, 2)), ('Condition08', 'm01', (0, 100, 0x40))],
         'Lin': [('Normal', 'm0%d' % n, PLAIN) for n in range(1, 6)]}
CLIPS = {'DIE': 23, 'RETREAT': 14}; SILENT = ['Nom']

def read(path):
    """[(code, [(text, chance, priority, condition)])], checked against the row numbers the format keeps"""
    T = Table(path, '待機会話'); f = T.f; out = []; i, t = T.info(); assert t['rs'] == 48
    for r in range(i['count']):
        o = i['rows'] + 48 * r; code = f.target(o + 8)[1]; no, n, _, gid = struct.unpack_from('<4H', f.data, o + 16); kids = f.target(o + 32)[1]; assert no == r
        for c in range(n):
            q = kids + 48 * c; assert struct.unpack_from('<4H', f.data, q + 16) == (c, 1, 1, gid + 1 + c) and f.target(q + 8)[1] == code
        assert [o, code] in f.labels
        out.append((code, [(f.target(kids + 48 * c + 32)[1], *struct.unpack_from('<BBH', f.data, kids + 48 * c + 40)) for c in range(n)]))
    return out

def waiting(path):
    before = read(path); T = Table(path, '待機会話'); f = T.f; i, _ = T.info(); assert not {c for c, _ in before} & LINES.keys()
    f_u = lambda o: struct.unpack_from('<H', f.data, o)[0]
    last = i['rows'] + 48 * (i['count'] - 1); gid = f_u(last + 22) + f_u(last + 18) + 1
    model = i['rows']; child = bytes(f.data[f.target(model + 32)[1]:f.target(model + 32)[1] + 48]); parent = bytes(f.data[model:model + 48]); n = i['count']
    end = i['rows'] + 48 * n; f.insert(end, 48 * len(LINES)); at = i['at'] + (48 * len(LINES) if i['at'] >= end else 0)
    for k, (code, lines) in enumerate(LINES.items()):
        o = end + 48 * k; f.data[o:o + 48] = parent; T.text(o + 8, code); f.labels.append([o, code])
        struct.pack_into('<4H', f.data, o + 16, n + k, len(lines), 0, gid); b = f.append(bytes(48 * len(lines))); f.set_ptr(o + 32, ('d', b))
        for c, (kind, m, v) in enumerate(lines):
            q = b + 48 * c; f.data[q:q + 48] = child; T.text(q + 8, code); struct.pack_into('<4H', f.data, q + 16, c, 1, 1, gid + 1 + c)
            T.text(q + 32, TEXT % (kind, code, m)); struct.pack_into('<BBH', f.data, q + 40, *v)
        gid += 1 + len(lines)
    f.labels.sort(key=lambda e: e[0]); T.u16(at + 18, n + len(LINES)); T.save()
    assert read(path) == before + [(c, [(TEXT % (k, c, m), *v) for k, m, v in ls]) for c, ls in LINES.items()]

def write(romfs, game):
    waiting(romfs / 'GameData/GmapEvent.bin'); new = ['GameData/GmapEvent.bin']
    for lang in ('EN', 'JP'):
        names = index(romfs / ('Sound/V_%s.bin' % lang))
        for code in SILENT:
            for kind, n in CLIPS.items():
                path = names['V_%s_MID_%s_%s0_01' % (lang, kind, code)]; assert path.startswith('stream/') and not (game / path).exists() and not (romfs / 'Sound' / path).exists(), path
                clip = 'V/%s/PTV/%s0/V_%s_PTV_%s0_%02d' % (lang, code, lang, code, n)
                for a, b in (('stream/V_%s/%s.opus' % (lang, clip), path), ('lipsync/%s.lips' % clip, 'lipsync/' + path.split('/', 2)[2].replace('.opus', '.lips'))):
                    p = romfs / 'Sound' / b; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes((game / a).read_bytes()); new.append('Sound/' + b)
    return new

if __name__ == '__main__': print('\n'.join(write(Path(sys.argv[1]), Path(sys.argv[2]))))
