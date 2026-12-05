"""Gods only at their audience (owner 2026-12-05): "your throne talk never worked, if there is no audience option they are not
reachable. The gift and recruit options show up after audience talk"; "Stop them from roaming on the other days, they will be
absent on the other days and only available on the god day and Sunday"; Credna gets an audience on the god day (Saturday).
Game code (0xFD99A0): the audience day is the god's weekday (Jurah Thu, Mars Tue, Smyrnos Wed, Kalla Fri) or Sunday (any god);
the 謁見日<god> rows show then (施設アクセス可拡張 TempleAudience). Hub_000.bin changes:
- Part 1 throne rows 玉座マーズ / 玉座スミルノス / 玉座ジュラ / 玉座カーラ / 玉座クレール deleted (the gods are absent off audience
  days; gods_recruit_inside.py had added 自由行動 / 月会話 to them, which never offered a talk). Their two guards each
  (キャラ配置済 玉座<god>) are left in place and no longer show.
- 謁見日マーズ / 謁見日カーラ: アニメ再生 IdleSitLoop -> 固定アニメ再生 IdleSitLoop (keeps them seated through the gift / recruit
  talk that follows the audience; the game's own seated talkers use it, see throne_sit_fix.py).
- New 謁見日クレール (キャラ_A161_1部): a copy of 玉座クレール (same throne position) with 施設アクセス可拡張 [TempleAudience, クレール神殿],
  固定アニメ再生 IdleSitLoop, コリジョンとIK無視, キャラ強制表示. Needs credna_audience_code.py (the code knows 4 gods only).
- クレール_FW (Saturday Dagsion spot, キャラ_A1_1部) deleted; the game's キャラ_A160 'クレール' (room behind the temple) and both
  masked rows クレール仮面 (キャラ_A1_1部, Mon / Wed, IsClairHide -> ClairHide) deleted (owner: they keep Credna from showing up),
  so Part 1 places Credna only at the audience. 拠点_クレール仮面発見可 is read only by IsClairHide (checked: hub scripts,
  game scripts, GameData).
Run after gods_recruit_inside.py, throne_sit_fix.py, credna_sat_row.py. Backup p1rec/bak_godsaudience/Hub_000.bin; rebuilds
from it on each run; every other row is compared against it."""
import os, shutil, struct
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'; BK = '/home/claude/p1rec/bak_godsaudience/Hub_000.bin'
if not os.path.exists(BK): shutil.copy(P, BK)
SRC = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]
def load(path):
    ns = {}; exec(SRC.replace("P='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'", 'P=%r' % path), ns); return ns
def rows(ns):
    F = ns['F']; s = ns['s']; rs, sl = ns['CH']; out = []
    for lab in F.labels:
        try: c = struct.unpack_from('<H', F.data, lab[0] + 0x12)[0]; b = F.target(lab[0] + 0x20)[1]
        except Exception: continue
        if not str(lab[1]).startswith('キャラ'): continue
        for k in range(c):
            o = b + rs * k
            raw = bytearray(F.data[o:o + rs])
            for q in range(0, rs, 8):
                if o + q in F.ptr: raw[q:q + 8] = b'P' * 8          # pointers move when rows are inserted / deleted
            raw[0x10:0x18] = b'I' * 8                                # row index / group id
            out.append((lab[1], s(o + 40), s(o + 32), str(ns['get_scripts'](o, sl)), bytes(raw).hex()))
    return out
ns = load(BK); F = ns['F']; rs, sl = ns['CH']; fr = ns['find_rows']; gs = ns['get_scripts']; ss = ns['set_scripts']
def one(g, lab):
    r = fr(g, rs, lab); assert len(r) == 1, (g, lab, r); return r[0]
SIT = ('アニメ再生', ['IdleSitLoop'])   # the game's own audience-row sit (fixed sit removed 2026-12-05, see CHANGES)
# 1. (removed) Mars / Kalla audience rows keep the game's アニメ再生 IdleSitLoop
# 2. Credna's audience row, cloned from her throne row
t = one('キャラ_A161_1部', '玉座クレール'); assert F.target(t + 32)[1] == 'PID_クレール'
n = ns['append_row']('キャラ_A161_1部', rs, t)
F.set_ptr(n + 40, ('s', '謁見日クレール'))
# slots 1-3 are conditions, 4-6 actions (the game's 謁見日マーズ / カーラ layout; owner 2026-12-05: Credna still missing
# with the actions packed into slots 2-4)
ss(n, sl, [('施設アクセス可拡張', ['TempleAudience', 'クレール神殿']), None, None, SIT, ('コリジョンとIK無視', []), ('キャラ強制表示', [])])
# 2b. Credna's audience receptionist (owner 2026-12-05: Credna on his throne on Saturday but no audience options). The audience
#     is started from each temple's receptionist row <god>謁見受付 (RegisterTempleAudience <temple> runs the script that offers
#     the "Do you desire an audience?" choice, Script/hub/Hub_000_Common); Credna's temple never had one. Copied from マーズ謁見受付
#     (the 5 temples share one interior: shop priest and throne rows sit at the same coordinates), same person
#     PID_拠点_謁見受付2 (mob persons are placed in several groups in the game's own data).
r = one('キャラ_A120_1部', 'マーズ謁見受付'); assert F.target(r + 32)[1] == 'PID_拠点_謁見受付2'
assert gs(r, sl) == [('施設アクセス可拡張', ['TempleAudience', 'マーズ神殿']), ('RegisterTempleAudience', ['マーズ神殿']), ('施設アイコン付与', ['TempleAudience', 'マーズ神殿'])], gs(r, sl)
lay = [(ns['s'](r + so) if (r + so) in F.ptr else None) for so, ao in sl]
assert lay == ['施設アクセス可拡張', None, None, 'RegisterTempleAudience', '施設アイコン付与', None], lay
q = ns['append_row']('キャラ_A161_1部', rs, r)
F.set_ptr(q + 8, ('s', 'キャラ_A161_1部')); F.set_ptr(q + 40, ('s', 'クレール謁見受付'))
ss(q, sl, [('施設アクセス可拡張', ['TempleAudience', 'クレール神殿']), None, None, ('RegisterTempleAudience', ['クレール神殿']),
           ('施設アイコン付与', ['TempleAudience', 'クレール神殿'])])
# 3. Credna's other Part 1 spots go (owner 2026-12-05: "Remove it bc that is what prevents him from showing up. Same with the
#    masked spots"): the game's A160 row (room behind the temple) and both masked rows クレール仮面 (Mon / Wed, IsClairHide)
o = one('キャラ_A160', 'クレール'); assert gs(o, sl) == [('曜日指定', ['月', '火', '水', '木', '金', '日'])], gs(o, sl)
mk = fr('キャラ_A1_1部', rs, 'クレール仮面'); assert len(mk) == 2 and all(F.target(x + 32)[1] == 'PID_クレール' for x in mk), mk
ns['delete_rows']('キャラ_A1_1部', rs, mk)
# 4. deletions (offsets recomputed per group, after the insert)
for g, lab in (('キャラ_A120_1部', '玉座マーズ'), ('キャラ_A130_1部', '玉座スミルノス'), ('キャラ_A110_1部', '玉座ジュラ'),
               ('キャラ_A150_1部', '玉座カーラ'), ('キャラ_A161_1部', '玉座クレール'), ('キャラ_A1_1部', 'クレール_FW'), ('キャラ_A160', 'クレール')):
    ns['delete_rows'](g, rs, [one(g, lab)])
open(P, 'wb').write(F.encode())
# check against the backup
A = rows(load(BK)); B = rows(load(P))
key = lambda r: (r[0], r[1], r[2])
ka = {}; [ka.setdefault(key(r), []).append(r) for r in A]; kb = {}; [kb.setdefault(key(r), []).append(r) for r in B]
gone = sorted(set(ka) - set(kb), key=str); new = sorted(set(kb) - set(ka), key=str)
assert gone == sorted([('キャラ_A120_1部', '玉座マーズ', 'PID_マーズ'), ('キャラ_A130_1部', '玉座スミルノス', 'PID_スミルノス'), ('キャラ_A110_1部', '玉座ジュラ', 'PID_ジュラ'),
                       ('キャラ_A150_1部', '玉座カーラ', 'PID_カーラ'), ('キャラ_A161_1部', '玉座クレール', 'PID_クレール'), ('キャラ_A1_1部', 'クレール_FW', 'PID_クレール'),
                       ('キャラ_A160', 'クレール', 'PID_クレール'), ('キャラ_A1_1部', 'クレール仮面', 'PID_クレール')], key=str), gone
assert len(ka[('キャラ_A1_1部', 'クレール仮面', 'PID_クレール')]) == 2
assert new == [('キャラ_A161_1部', 'クレール謁見受付', 'PID_拠点_謁見受付2'), ('キャラ_A161_1部', '謁見日クレール', 'PID_クレール')], new
chg = [k for k in ka if k in kb and sorted(ka[k], key=str) != sorted(kb[k], key=str)]
assert chg == [], chg
na, nb_ = load(BK), load(P)
t0 = na['find_rows']('キャラ_A161_1部', rs, '玉座クレール')[0]; n0 = nb_['find_rows']('キャラ_A161_1部', rs, '謁見日クレール')[0]
pa, pb = struct.unpack_from('<4f', na['F'].data, t0 + 80), struct.unpack_from('<4f', nb_['F'].data, n0 + 80)
assert pa == pb, (pa, pb)
print('new rows', [kb[k][0][3] for k in new]); print('position (same as the throne row):', pb)
r0 = na['find_rows']('キャラ_A120_1部', rs, 'マーズ謁見受付')[0]; q0 = nb_['find_rows']('キャラ_A161_1部', rs, 'クレール謁見受付')[0]
assert struct.unpack_from('<4f', na['F'].data, r0 + 80) == struct.unpack_from('<4f', nb_['F'].data, q0 + 80)
assert nb_['s'](q0 + 8) == 'キャラ_A161_1部'
lay = [(nb_['s'](q0 + so) if (q0 + so) in nb_['F'].ptr else None) for so, ao in sl]
assert lay == ['施設アクセス可拡張', None, None, 'RegisterTempleAudience', '施設アイコン付与', None], lay
print('receptionist', nb_['get_scripts'](q0, sl), struct.unpack_from('<4f', nb_['F'].data, q0 + 80))
for g, lab in (('キャラ_A120_1部', '謁見日マーズ'), ('キャラ_A161_1部', '謁見日クレール')):
    o = nb_['find_rows'](g, rs, lab)[0]; lay = [(nb_['s'](o + so) if (o + so) in nb_['F'].ptr else None) for so, ao in sl]
    assert lay == ['施設アクセス可拡張', None, None, 'アニメ再生', 'コリジョンとIK無視', 'キャラ強制表示'], (lab, lay)
for k in chg: print('changed', k, kb[k][0][3])
print('rows', len(A), '->', len(B))
