"""Credna in Part 3 Dagsion: the hub drops army units whose whereabouts (GameData/Situation.bin) are not this hub,
except persons the hub script exempts with hub::PushSituationIgnorePerson (the game exempts Anna and Miwai in
Script/hub/Hub_000 Initialize). Credna's whereabouts are 行方不明 from 1449/12/14 on; this adds her to that list."""
import sys, zstandard
sys.path.insert(0, '/home/claude/asf')
import asf
SRC = '/home/claude/hubx/Hub_000.bin'; OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Script/hub/Hub_000.bin.zst'
m = asf.load(SRC); f = m['funcs'][0]
assert f['name'] == b'Initialize' and f['bc'] == [[63], [98, 0], [61, 0], [63], [98, 2], [61, 0], [63], [10, 0]]
assert m['ufuncs'][0][1]['name'] == b'PushSituationIgnorePerson' and m['ustrings'][0] == 'PID_アンナ'.encode()
b = 'PID_クレール'.encode()
if b not in m['ustrings']: m['ustrings'].append(b)
i = m['ustrings'].index(b) * 2
f['bc'] = f['bc'][:6] + [[63], [98, i], [61, 0]] + f['bc'][6:]
raw = asf.dump(m); open('/tmp/Hub_000.fw.bin', 'wb').write(raw); m2 = asf.load('/tmp/Hub_000.fw.bin')
assert asf.dump(m2) == raw and len(m2['funcs']) == len(m['funcs']) and m2['funcs'][0]['bc'] == f['bc']
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(raw))
import dis
dis.dis(m2, m2['funcs'][0]); print(len(raw), len(open(SRC, 'rb').read()))
