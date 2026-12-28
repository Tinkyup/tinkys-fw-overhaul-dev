"""Nomved's battle voice (owner, 2026-12-28: "Make sure every area a recruitable character should have is covered (combat, hub life,
etc)"). usage: nomved_voice.py <romfs of the mod> <Sound folder of update 131072>

The game registers all 53 battle cues V_AV_Nom0_* (sound data and V_EN / V_JP.bin), the same names as Lind's, but holds no audio for
them: stream/V_*/V/*/AV has no Nom0 folder in the base game, update 131072 or patch 1.2. His 40 hub reactions (V_PTV_Nom0_01..40) are
real recordings of 0.6 to 2.2 s. Each battle cue gets one of them, byte for byte, with its lip-sync file, at the path the voice index
already names; the index and the sound data are not changed. The choice goes by the reaction's mood name (PTV list in
orpheus_voice.py) and its length, not by listening. The link lines use Strategy_Join and Thanks (native12/link_voice.py).

The bird perch plays V_PTV_<code>_Bird, a random one of nine reactions; every vanilla recruit has that cue and he does not. It is added to
the mod's own sound data file 126-150 the way perch_native.py added Lind's."""
import sys
import zstandard
from pathlib import Path
import perch_native as perch
BANK = 'Data/Voice/data_sound_V_System_126-150.elf.zst'
BIRD = b'V_PTV_Nom0_Bird'
MOOD = {   # cue -> reaction numbers of its variants _00, _01, ...
    'Attack_HF': (22, 12), 'Attack_H': (13, 22, 12, 34), 'Attack_LF': (22, 28), 'Attack_L': (28, 38, 22, 39, 37, 36, 29),
    'Cheer': (19, 28), 'Cheer_Senior': (19, 11), 'Critical': (13, 12, 27, 22), 'Damage_D': (23,), 'Damage_H': (24, 15, 25), 'Damage_L': (15, 29, 39),
    'Dodge': (37, 18, 35), 'Select_A': (8,), 'Select_B': (37,), 'Select_C': (40,), 'Strategy': (22, 34, 36), 'Strategy_Join': (38, 28),
    'Strategy_Join_Senior': (38, 34), 'Thanks': (20, 21), 'Thanks_Senior': (21, 20), 'WinN': (28, 35, 18), 'WinP': (11, 16, 19)}

def index(path):
    flip = bytes(range(255, -1, -1)); f = path.read_bytes()[1:-4].split(b'\0')[:-1]
    return {a.translate(flip).decode(): b.translate(flip).decode() for a, b in zip(f[::3], f[1::3])}

def build(mod, game):
    """{path below Sound: bytes}"""
    out = {}
    for lang in ('EN', 'JP'):
        cues = {k: v for k, v in index(mod / ('V_%s.bin' % lang)).items() if k.startswith('V_%s_AV_Nom0_' % lang)}
        want = {'V_%s_AV_Nom0_%s_%02d' % (lang, cue, i): n for cue, ns in MOOD.items() for i, n in enumerate(ns)}
        assert cues.keys() == want.keys(), cues.keys() ^ want.keys()
        for cue, n in want.items():
            clip = 'V_%s_PTV_Nom0_%02d' % (lang, n); path = cues[cue]
            assert path.endswith('/%s.opus' % cue) and not (game / path).exists(), path
            audio = (game / ('stream/V_%s/V/%s/PTV/Nom0/%s.opus' % (lang, lang, clip))).read_bytes(); assert audio[:4] == b'\x01\0\0\x80'
            out[path] = audio
            out['lipsync/' + path.split('/', 2)[2].replace('.opus', '.lips')] = (game / ('lipsync/V/%s/PTV/Nom0/%s.lips' % (lang, clip))).read_bytes()
    assert len(out) == 4 * 53
    return out

def bird(path):
    """the sound data file with the perch cue"""
    raw = zstandard.decompress(path.read_bytes()); bank, old = perch.Bank(raw), perch.Bank(raw); assert BIRD not in old.seq
    clips = [b'V_PTV_Nom0_%02d' % n for n in perch.HAPPY]; assert set(clips) <= old.single
    (_, parent), sample = old.bird(b'V_PTV_Tro0_Bird'); child, = {t for _, t in sample}; assert [int(c[-2:]) for c, _ in sample] == list(perch.HAPPY)
    data = bank.extend({BIRD: clips}, parent, child); new = perch.Bank(data)
    assert new.seq.keys() == old.seq.keys() | {BIRD} and new.single == old.single and new.bird(BIRD) == ((BIRD, parent), [(c, child) for c in clips])
    delta = new.end - old.end; move = lambda a: a + delta if a >= old.end else a
    assert new.data[:old.end] == old.data[:old.end] and new.data[new.end + 16:len(old.data) + delta] == old.data[old.end + 16:] and new.strs.startswith(old.strs)
    assert all(new.rel[move(a)] == (x, move(b) if x == old.info(3) else b) for a, (x, b) in old.rel.items())
    return zstandard.ZstdCompressor(level=16).compress(data)

def write(romfs, game):
    out = build(romfs / 'Sound', game); out[BANK] = bird(romfs / 'Sound' / BANK)
    for name, data in out.items():
        path = romfs / 'Sound' / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
    return ['Sound/' + n for n in out]

if __name__ == '__main__': print(len(write(Path(sys.argv[1]), Path(sys.argv[2]))), 'files')
