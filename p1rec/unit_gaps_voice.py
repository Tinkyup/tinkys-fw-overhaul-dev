"""Voice files, cues and index entries of unit_gaps.py. Nothing here was chosen by ear.

- A line whose own clip is named in V_EN / V_JP.bin but has no file plays nothing: the game takes the named clip before the reaction
  (0x115a770, 131072). Cleobulus, Myson and Gladius (defeat, level up, class change, hub life) and the defeat and retreat lines of
  Fortuna, Credna, Kalla, Churness and Chiara get the unit's own reaction, byte for byte with its lip-sync, at the named path: the reaction
  the text names (PartVoice), Despair (23) for a defeat and Sorrow (14) for a retreat.
- Jurah, Smyrnos and Klapka have recorded Call / Response lines, but the sound data left those three cues without a name. The cues are
  added like the perch cues (perch_native.py). native12/link_voice.py takes them out of the list that plays substitutes.
- Anna: 1.2 ships six arena and two temple recordings that no index names. They are added to V_EN / V_JP.bin."""
import re
import zstandard
import msbtx
import perch_native as perch
from nomved_voice import index
from unit_gaps_text import ANNA, FILES
DEAD = {**dict.fromkeys('Cle Mys Gra'.split(), FILES), **dict.fromkeys('Fot Cla Car Cir Che'.split(), ['Die'])}
CUES = {'000-025': ('Jun0', 'Smi0'), '126-150': ('Kra0',)}
CLIPS = {'Call': 3, 'Response': 2, 'Response_Senior': 2}

def lines(romfs, names):
    """[(line, unit, reaction number)] of the lines whose named clip should get a file"""
    out = []
    for fn in FILES:
        m, _ = msbtx.load(str(romfs / ('Msg/USen/%s.msbt.zst' % fn)))
        for label, j in sorted(m.labels.items()):
            c = re.match(r'MID_(?:SV_)?(?:(DIE|RETREAT)|[A-Za-z]+(?:_LevelUp)?(?:_Max|_Min)?)_(%s)0?_(?:m\d\d_)?\d+$' % '|'.join(DEAD), label)
            if c and fn in DEAD[c[2]] and 'V_EN_' + label in names: out.append((label, c[2], {'DIE': 23, 'RETREAT': 14}.get(c[1]) or m.atr_recs[j][53]))
    return out

def plan(romfs, roots):
    """{new path below Sound: source path below Sound}"""
    find = lambda rel: next((r / 'Sound' / rel for r in roots if (r / 'Sound' / rel).exists()), None); out = {}
    for lang in ('EN', 'JP'):
        names = index(romfs / ('Sound/V_%s.bin' % lang)); todo = lines(romfs, index(romfs / 'Sound/V_EN.bin')); assert len(todo) == 120, len(todo)
        for label, code, n in todo:
            path = names['V_%s_%s' % (lang, label)]; clip = 'V/%s/PTV/%s0/V_%s_PTV_%s0_%02d' % (lang, code, lang, code, n); assert n and path.startswith('stream/') and not (romfs / 'Sound' / path).exists()
            if find(path): print('has a file:', path); continue
            assert names['V_%s_PTV_%s0_%02d' % (lang, code, n)] == 'stream/V_%s/%s.opus' % (lang, clip)
            for a, b in (('stream/V_%s/%s.opus' % (lang, clip), path), ('lipsync/%s.lips' % clip, 'lipsync/' + path.split('/', 2)[2].replace('.opus', '.lips'))):
                out[b] = find(a); assert out[b], a
        for code in sum(CUES.values(), ()):
            for kind, n in CLIPS.items():
                for i in range(n): path = names['V_%s_AV_%s_%s_%02d' % (lang, code, kind, i)]; assert find(path), path
        for label in ANNA: assert find(anna(lang, label)), label
    return out

def anna(lang, label): return 'stream/V_%s/V/%s/MID/SV/%s/V_%s_%s.opus' % (lang, lang, label.split('_')[2], lang, label)

def cues(path, codes):
    raw = zstandard.ZstdDecompressor().decompressobj().decompress(path.read_bytes()); bank, old = perch.Bank(raw), perch.Bank(raw)
    rows = {b'V_AV_%s_%s' % (c.encode(), k.encode()): [b'V_AV_%s_%s_%02d' % (c.encode(), k.encode(), i) for i in range(n)] for c in codes for k, n in CLIPS.items()}
    assert not rows.keys() & old.seq.keys(); kinds = {(old.bird(b'V_AV_%s_Call_Senior' % c.encode())[0][1], t) for c in codes for _, t in old.bird(b'V_AV_%s_Call_Senior' % c.encode())[1]}
    (parent, child), = kinds; data = bank.extend(rows, parent, child); new = perch.Bank(data)
    assert new.seq.keys() == old.seq.keys() | rows.keys() and new.single == old.single
    for k, v in rows.items(): assert new.bird(k) == ((k, parent), [(c, child) for c in v])
    delta = new.end - old.end; move = lambda a: a + delta if a >= old.end else a
    assert new.data[:old.end] == old.data[:old.end] and new.data[new.end + 16:len(old.data) + delta] == old.data[old.end + 16:] and new.strs.startswith(old.strs)
    assert all(new.rel[move(a)] == (x, move(b) if x == old.info(3) else b) for a, (x, b) in old.rel.items())
    path.write_bytes(zstandard.ZstdCompressor(level=16).compress(data))

def write(romfs, roots):
    new = []
    for b, a in plan(romfs, roots).items():
        q = romfs / 'Sound' / b; q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(a.read_bytes()); new.append('Sound/' + b)
    for part, codes in CUES.items(): rel = 'Sound/Data/Voice/data_sound_V_System_%s.elf.zst' % part; cues(romfs / rel, codes); new.append(rel)
    flip = bytes(range(255, -1, -1))
    for lang in ('EN', 'JP'):
        q = romfs / ('Sound/V_%s.bin' % lang); raw = q.read_bytes(); old = index(q); add = {'V_%s_%s' % (lang, l): anna(lang, l) for l in ANNA}; assert raw[-5:] == bytes(5) and not add.keys() & old.keys()
        q.write_bytes(raw[:-4] + b''.join(k.encode().translate(flip) + b'\0' + v.encode().translate(flip) + b'\0\x01\0' for k, v in add.items()) + bytes(4))
        assert index(q) == {**old, **add}; new.append('Sound/V_%s.bin' % lang)
    return new
