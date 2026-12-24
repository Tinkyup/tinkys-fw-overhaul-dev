"""Prepare the Original Difficulty reference tree in place for pack_switch_dispos_data.py.
Left out (owner's choice, 2026-11-29): the Hard enemy stat buff, enemy skills by class and Hard bosses' extra skill,
12-enemy skirmishes. Enemy levels following the army stay.
- Skill.bin SID_難易度_強化: multipliers and its learn-with skill (hidden Hit +30) back to the base game's.
- Job.bin 敵軍スキル (enemy-only class skills): base game's lists; classes the mod added get none.
- Person.bin 難易度差分: every base-game difficulty row back to its base contents, and every base-game person's
  difficulty link back to the base game's (the DID_FW_Hard_* rows the mod added are then unused).
- Gmap.bin 勢力 メンバー: base game's member lists (4-6 per force).
- Dispos Tr*E_* (44 encounter maps): rebuilt from the base game's files (its 6 enemy slots per side) plus the pack's 8
  player slots per side (deploy/skirmish_player12.py).
- Growths: Person personal growths, Job class growths and base-game skills' growth bonuses back to the base game's.
- Enemy AI passes (ai_arts.py / ai_wake_weak.py / ai_flag_heal.py / enemy_ai_pass4.py, logged in ai_changes.json / 2 / 3 / 4): reverted
  (incl. the no-0-damage flag, the healing items and the captains' battalions). Person 強制戦技 stays: base-game AI rows never try it.
Usage: make_nodiff.py <tree>"""
import sys, os, glob, struct
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/gd'); sys.path.insert(0, '/home/claude/work33')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
T = sys.argv[1]; GD = T + '/Mods/romfs/GameData/'; V = '/home/claude/gd/x/GameData/'

class Tab:
    def __init__(s, path, inst):
        s.K = IsFile(open(path, 'rb').read()); S = Schema(s.K)
        s.i = [x for x in S.inst if x['name'] == inst][0] if isinstance(inst, str) else S.inst[inst]
        s.t = S.types[s.i['type']]; s.F = s.t['fields']; s.fn = [f[0] for f in s.F]
        s.rows = {key(s.K, s.i['rows'] + s.t['rs'] * r): s.i['rows'] + s.t['rs'] * r for r in range(s.i['count'])}
    def get(s, k, j): return cell(s.K, s.rows[k], s.F[j])
    def set_list(s, k, j, items):
        a = s.rows[k] + s.F[j][3]
        if not items: struct.pack_into('<HH', s.K.data, a, 0, 16); s.K.ptr.pop(a + 8, None); struct.pack_into('<Q', s.K.data, a + 8, 0); return
        arr = s.K.append(bytes(16 * len(items)))
        for n, x in enumerate(items): s.K.set_ptr(arr + 16 * n, ('s', x))
        struct.pack_into('<HH', s.K.data, a, len(items), 16); s.K.set_ptr(a + 8, ('d', arr))
    def set_nested(s, k, j, lists):
        a = s.rows[k] + s.F[j][3]
        if not lists: struct.pack_into('<HH', s.K.data, a, 0, 16); s.K.ptr.pop(a + 8, None); struct.pack_into('<Q', s.K.data, a + 8, 0); return
        outer = s.K.append(bytes(16 * len(lists)))
        for m, cs in enumerate(lists):
            inner = s.K.append(bytes(16 * len(cs)))
            for n, x in enumerate(cs): s.K.set_ptr(inner + 16 * n, ('s', x))
            struct.pack_into('<HH', s.K.data, outer + 16 * m, len(cs), 16); s.K.set_ptr(outer + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', s.K.data, a, len(lists), 16); s.K.set_ptr(a + 8, ('d', outer))
    def set_ref(s, k, j, name):          # 'data' single reference (stored like a string pointer)
        a = s.rows[k] + s.F[j][3]
        if name: s.K.set_ptr(a, ('s', name))
        else: s.K.ptr.pop(a, None); s.K.data[a:a + 16] = bytes(16)
    def restore(s, k, j, val):
        ty = s.F[j][1]
        if ty == 'data[]': s.set_list(k, j, val)
        elif ty == 'data[,]': s.set_nested(k, j, val)
        elif ty == 'data': s.set_ref(k, j, val)
        else:
            fmt = {'s8': '<b', 'u8': '<B', 'b8': '<B', 's16': '<h', 'u16': '<H', 'b16': '<H', 's32': '<i', 'u32': '<I', 'f32': '<I', 'float': '<I'}[ty]
            struct.pack_into(fmt, s.K.data, s.rows[k] + s.F[j][3], val)
    def save(s, path): open(path, 'wb').write(s.K.encode())
log = []
# Skill.bin: SID_難易度_強化
S, SV = Tab(GD + 'Skill.bin', 0), Tab(V + 'Skill.bin', 0)
k = 'SID_難易度_強化'
for j in range(len(S.F)):
    if S.F[j][1] in ('string', 'string[]', 'u8[]', 's16[]'): continue
    a, b = S.get(k, j), SV.get(k, j)
    if a != b: S.restore(k, j, b); log.append(('Skill', k, S.fn[j][:6], a, b))
S.save(GD + 'Skill.bin')
# Job.bin 敵軍スキル
J, JV = Tab(GD + 'Job.bin', 0), Tab(V + 'Job.bin', 0); je = J.fn.index('敵軍スキル'); n = 0
for k in J.rows:
    want = JV.get(k, je) if k in JV.rows else []
    if J.get(k, je) != want: J.restore(k, je, want); n += 1
J.save(GD + 'Job.bin'); log.append(('Job', '敵軍スキル restored', n))
# Person.bin 難易度差分 rows + links
D, DV = Tab(GD + 'Person.bin', '難易度差分'), Tab(V + 'Person.bin', '難易度差分'); n = 0
for k in DV.rows:
    for j in range(len(D.F)):
        if D.get(k, j) != DV.get(k, j): D.restore(k, j, DV.get(k, j)); n += 1
D.save(GD + 'Person.bin')
_EG = {k for f_, k, j_, a_, b_ in __import__('json').load(open('/home/claude/p1rec/enemy_growth.json')) if f_ == 'Person.bin'}
PP, PV = Tab(GD + 'Person.bin', '個人'), Tab(V + 'Person.bin', '個人'); jd = PP.fn.index('難易度差分'); m = 0
for k in PV.rows:
    if k in PP.rows and PP.get(k, jd) != PV.get(k, jd): PP.restore(k, jd, PV.get(k, jd)); m += 1
PP.save(GD + 'Person.bin'); log.append(('Person', 'difficulty cells restored', n, 'links restored', m))
# Growths back to the base game's (owner, 2026-11-30: end users bring their own growth modifiers)
# Person 個人 personal growth (HP..魅力, 9 cells after '成長率' start): every base-game row that has growths gets the base
# game's; a playable unit the base game gives no growths (Fortuna, Orpheus ...) keeps the pack's design minus the pack's
# +10; rows without base growths that are not playable (summons) are left alone.
PP, PV = Tab(GD + 'Person.bin', '個人'), Tab(V + 'Person.bin', '個人'); G0, NO = 87, PP.fn.index('通し番号'); n = m = 0
assert [PP.fn[j] for j in range(G0, G0 + 9)] == [PV.fn[j] for j in range(G0, G0 + 9)]
for k in PP.rows:
    cur = [PP.get(k, j) for j in range(G0, G0 + 9)]
    base = [PV.get(k, j) for j in range(G0, G0 + 9)] if k in PV.rows else [0] * 9
    if any(base) or k in _EG: want = base   # _EG: enemies given growth by enemy_growth.py (main packs only)
    elif any(cur) and '召喚' not in k: want = [max(0, v - 10) if v > 1 else v for v in cur]; m += 1; log.append(('designed growth -10', k, cur))
    else: continue
    if want != cur:
        for q in range(9): PP.restore(k, G0 + q, want[q])
        n += 1
PP.save(GD + 'Person.bin'); log.append(('Person', 'personal growths restored', n, 'of which designed -10', m))
# Job class growth for player units (cells 67-77) and the enemy set (56-66)
J, JV = Tab(GD + 'Job.bin', 0), Tab(V + 'Job.bin', 0); n = 0
for k in JV.rows:
    if k not in J.rows: continue
    ch = [j for j in range(56, 78) if J.get(k, j) != JV.get(k, j)]
    for j in ch: J.restore(k, j, JV.get(k, j))
    n += bool(ch)
J.save(GD + 'Job.bin'); log.append(('Job', 'class growths restored', n))
# Skill growth bonuses (cells 108-116) of base-game skills
S, SV = Tab(GD + 'Skill.bin', 0), Tab(V + 'Skill.bin', 0); n = 0
for k in SV.rows:
    if k not in S.rows: continue
    ch = [j for j in range(108, 117) if S.get(k, j) != SV.get(k, j)]
    for j in ch: S.restore(k, j, SV.get(k, j))
    if ch: n += 1; log.append(('Skill growth bonus restored', k))
S.save(GD + 'Skill.bin'); log.append(('Skill', 'growth-bonus rows restored', n))
# Gmap.bin 勢力 メンバー
G, GV = Tab(GD + 'Gmap.bin', '勢力'), Tab(V + 'Gmap.bin', '勢力'); jm = G.fn.index('メンバー'); n = 0
for k in GV.rows:
    if G.get(k, jm) != GV.get(k, jm): G.restore(k, jm, GV.get(k, jm)); n += 1
G.save(GD + 'Gmap.bin'); log.append(('Gmap', 'member lists restored', n))
# Enemy AI passes (ai_arts.py -> ai_changes.json, ai_wake_weak.py -> ai_changes2.json): main packs only (owner).
# Undone newest first; every logged cell goes back to its earlier value (person and current value checked first).
import json as _json
_n = 0
for _log in [_p for _p in ('/home/claude/p1rec/ai_changes5.json','/home/claude/p1rec/ai_changes4.json') if os.path.exists(_p)] + ['/home/claude/p1rec/ai_changes3.json', '/home/claude/p1rec/ai_changes2.json', '/home/claude/p1rec/ai_changes.json']:
  for _f in _json.load(open(_log)):
    _p = GD + 'Dispos/' + _f['file']
    if _f['new_file']:
        if os.path.exists(_p): os.remove(_p)
        continue
    _K = IsFile(open(_p, 'rb').read()); _S = Schema(_K); _t = _S.types[_S.inst[0]['type']]; _F = {f[0]: f for f in _t['fields']}
    _lab = {(n if isinstance(n, str) else _K.pstr(n)): lo for lo, n in _K.labels}
    for _c in _f['changes']:
        _fld = _c.get('field', '攻撃'); _b = _K.target(_lab[_c['group']] + 0x20)[1]; _o = _b + _t['rs'] * _c['idx']
        assert cell(_K, _o, _F['個人']) == _c['pid'] and cell(_K, _o, _F[_fld]) == _c['new'], (_f['file'], _c)
        _a = _o + _F[_fld][3]
        if isinstance(_c['new'], int): struct.pack_into('<B' if _F[_fld][1] == 'u8' else '<I', _K.data, _a, _c['old'])
        elif _c['old'] is None: _K.ptr.pop(_a, None); _K.data[_a:_a + 8] = bytes(8)
        else: _K.set_ptr(_a, ('s', _c['old']))
        _n += 1
    open(_p, 'wb').write(_K.encode())
log.append(('Dispos', 'enemy AI pass reverted, cells', _n))
# Dispos encounter maps
tr = glob.glob(GD + 'Dispos/Tr*E_*.bin')
sys.path.insert(0, '/home/claude/deploy'); import skirmish_player12 as SP; _bm = SP.bfmap(); _res = []
for p in tr:     # back to the base game's enemy side, but with the pack's player slots per side (8) (owner, 2026-11-30)
    _res.append(SP.extend(V + 'Dispos/' + os.path.basename(p), p, _bm))
log.append(('Dispos', 'encounter maps rebuilt from the base game + %d player slots' % SP.N, len(tr), [r for r in _res if not isinstance(r[1], dict) or any(v < SP.N for v in r[1].values())]))
for x in log: print(*x)
