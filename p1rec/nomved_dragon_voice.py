"""Voice of Nomved's dragon form (2026-12-28; gap found by the audit of Nomved). usage: nomved_dragon_voice.py <romfs of the mod> <Sound folder of
update 131072>. The dragon's look FID_授けるもの（ノムヴェデ竜） names voice Nom2. V_EN / V_JP.bin name 30 battle clips V_AV_Nom2_* each, the same
set as Seteth's Set2, but no file exists for them. Each gets the reaction the same cue of his human voice uses (MOOD in nomved_voice.py), byte
for byte, with its lip-sync file: his plain voice, not lowered like the other dragons'. Index and sound data are not changed."""
import sys
from pathlib import Path
from nomved_voice import MOOD, index

def build(mod, game):
    """{path below Sound: bytes}"""
    out = {}
    for lang in ('EN', 'JP'):
        names = index(mod / ('V_%s.bin' % lang)); pick = lambda c: {k for k in names if k.startswith('V_%s_AV_%s_' % (lang, c))}
        cues = pick('Nom2'); assert len(cues) == 30 and {k.replace('Nom2', 'Set2') for k in cues} == pick('Set2')
        for cue in sorted(cues):
            kind, i = cue.split('_Nom2_')[1].rsplit('_', 1); clip = 'V_%s_PTV_Nom0_%02d' % (lang, MOOD[kind][int(i)]); path = names[cue]
            assert path.startswith('stream/V_%s/' % lang) and path.endswith('/%s.opus' % cue) and not (game / path).exists() and not (mod / path).exists(), path
            audio = (game / ('stream/V_%s/V/%s/PTV/Nom0/%s.opus' % (lang, lang, clip))).read_bytes(); assert audio[:4] == b'\x01\0\0\x80'
            out[path] = audio
            out['lipsync/' + path.split('/', 2)[2].replace('.opus', '.lips')] = (game / ('lipsync/V/%s/PTV/Nom0/%s.lips' % (lang, clip))).read_bytes()
    assert len(out) == 4 * 30
    return out

def write(romfs, game):
    out = build(romfs / 'Sound', game)
    for name, data in out.items():
        path = romfs / 'Sound' / name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
    return ['Sound/' + n for n in out]

if __name__ == '__main__': print(len(write(Path(sys.argv[1]), Path(sys.argv[2]))), 'files')
