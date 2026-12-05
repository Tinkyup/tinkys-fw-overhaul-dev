"""Owner 2026-12-05: "When does Anna start appearing? Make her able to roam in part1" / "You should let them bypass the
missing state bc that prevents them from showing up in dagsion"; asked, chose "Join random placement" for Anna.
Traced (game code):
  - hub::PushSituationIgnorePerson (native 0xCE29A0) adds the person to a list at [[0x2233E08]+0x38].
  - 0xFB3D60 (per-character placement check) returns 0 for a person on that list (0xFB3FB0 scan -> 0xFB41D4 w0 = 0),
    the same result as for whereabouts "Null".
  - The random free-roam placement 0xFB15C0 skips a character when 0xFB3D60 returns 0 (0xFB6950 / 0xFB6954 tbz).
  So the list (base game: Anna, Miwai, in Script/hub/Hub_000 Initialize) takes a character OUT of random placement;
  only their own hub rows place them. Anna is on it, so she never roamed.
Change:
  1. Script/hub/Hub_000.bin.zst (new file, from the game's script /home/claude/hubx/Hub_000.bin): Initialize no longer
     pushes PID_アンナ (Miwai kept). Supersedes credna_situation.py (its file was taken out on 2026-11-27).
  2. GameData/Situation.bin (in place; backup bak_recruitsit/Situation.bin): every 行方不明 entry of these recruits
     becomes 帝都ダグシオン (cell copied from Jurah's 1449/1/1 row), so whereabouts no longer block them:
       Anna (Part 1 to 1449/9/16, Part 2, Part 3), Credna (from 1449/12/14), Aswan (to 1449/2/28, from 1449/11/29),
       Hong Hua (Part 2; her Part 3 entry has no place and follows it).
     Not changed: Cleobulus's village stays, Centurio's January trip, Kalla's / Credna's temple to 1449/3/1 (story).
Anna's random placement is still gated by the roam stub (roam_switch_code.py): recruit switch ON and Grand Festival
started, until she joins. Not verified in game. Idempotent."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/asf')
from isfile import IsFile
from isschema import Schema
from dump import cell
import asf
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
# 1. hub script
SRC = '/home/claude/hubx/Hub_000.bin'; OUT = R + 'Script/hub/Hub_000.bin.zst'
m = asf.load(SRC); f = m['funcs'][0]
assert f['name'] == b'Initialize' and f['bc'] == [[63], [98, 0], [61, 0], [63], [98, 2], [61, 0], [63], [10, 0]]
assert m['ufuncs'][0][1]['name'] == b'PushSituationIgnorePerson'
assert m['ustrings'][0] == 'PID_アンナ'.encode() and m['ustrings'][1] == 'PID_ミワイ'.encode()
f['bc'] = f['bc'][3:]
raw = asf.dump(m)
os.makedirs('/tmp/claude-1000', exist_ok=True); tmp = '/tmp/claude-1000/Hub_000.fw.bin'
open(tmp, 'wb').write(raw); m2 = asf.load(tmp)
assert asf.dump(m2) == raw and m2['funcs'][0]['bc'] == f['bc']
m0 = asf.load(SRC); assert len(m0['funcs']) == len(m2['funcs'])
assert all(a['bc'] == b['bc'] and a['name'] == b['name'] for a, b in zip(m0['funcs'][1:], m2['funcs'][1:]))
print('Initialize exempts:', [m2['ustrings'][x[1] // 2].decode() for x in m2['funcs'][0]['bc'] if x[0] == 98])
old = zstandard.ZstdDecompressor().decompress(open(OUT, 'rb').read(), max_output_size=1 << 26) if os.path.exists(OUT) else None
if old != raw: open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(raw)); print('hub script written')
# 2. Situation.bin
P = R + 'GameData/Situation.bin'; BK = '/home/claude/p1rec/bak_recruitsit/'
os.makedirs(BK, exist_ok=True)
if not os.path.exists(BK + 'Situation.bin'): shutil.copy(P, BK + 'Situation.bin')
PIDS = ['PID_アンナ', 'PID_クレール', 'PID_アスワン', 'PID_コウカ']
def load(path):
    F = IsFile(open(path, 'rb').read()); S = Schema(F); i = S.inst[0]; t = S.types[i['type']]
    lab = {lo: n for lo, n in F.labels}; cur = None; rows = {}
    for k in range(i['count']):
        o = i['rows'] + t['rs'] * k
        if o in lab: cur = lab[o]
        rows.setdefault(cur, []).append(o)
    return F, t, rows
F, t, rows = load(P); off = {x[0]: x[3] for x in t['fields']}; PL = off['滞在場所']
get = lambda o: [cell(F, o, x) for x in t['fields']]
src = rows['PID_ジュラ'][1]; assert get(src)[1:6] == [1449, 1, 1, 0, '帝都ダグシオン']
ch = 0
for pid in PIDS:
    for o in rows[pid]:
        if get(o)[5] == '行方不明':
            F.data[o + PL:o + PL + 16] = F.data[src + PL:src + PL + 16]
            for r in (0, 8):
                F.ptr.pop(o + PL + r, None)
                if src + PL + r in F.ptr: F.ptr[o + PL + r] = F.ptr[src + PL + r]
            ch += 1
if ch:
    F.slot_order = [s for s in F.slot_order if s in F.ptr] + [s for s in F.ptr if s not in set(F.slot_order)]
    open(P, 'wb').write(F.encode())
# check against the backup: only the place of those rows differs
F0, t0, rows0 = load(BK + 'Situation.bin'); F1, t1, rows1 = load(P)
assert {k: len(v) for k, v in rows0.items()} == {k: len(v) for k, v in rows1.items()}
diff = []
for pid in rows0:
    for a, b in zip(rows0[pid], rows1[pid]):
        x = [cell(F0, a, q) for q in t0['fields']]; y = [cell(F1, b, q) for q in t1['fields']]
        if x != y:
            assert pid in PIDS and x[5] == '行方不明' and y[5] == '帝都ダグシオン' and x[:5] + x[6:] == y[:5] + y[6:], (pid, x, y)
            diff.append((pid, x[0], x[1:4]))
assert not any(cell(F1, o, t1['fields'][5]) == '行方不明' for pid in PIDS for o in rows1[pid])
print('Situation rows changed now', ch, '| differ from backup:', diff)
