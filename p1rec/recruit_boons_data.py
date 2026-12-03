"""Recruit switches in the Boons of Salvation menu (owner's request).
- Reward.bin 因果報酬: one row per added Dagsion recruit, kinds 33.. (copy of the Dungeon Evasion row: one level,
  no value text), cost 0, no clear requirement. Row key = the kind's variable name suffix ('1章', ...), as the
  game's own first rows carry theirs.
- Achievement.msbt (USen / CNzh, from the base files): name and help per recruit.
- Hub_000.bin: each recruit's free-time row gets '!フラグチェック' [因果報酬_状態_<suffix>] in front: the row is
  dropped while that boon's state is 1 (OFF). Not bought or ON = shown, so nothing changes until a switch is used.
Needs the always-on code patch of recruit_boons_code.py (tables widened to 80 kinds)."""
import sys, struct, json, shutil, zstandard, collections
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; V = '/home/claude/gd/x/GameData/'
NAMES = ['0章','1章','2章','3章','4章','5章','6章','7章','8章','9章','10章','11章','12章','13章','0章以前','1章以前','2章以前','3章以前','4章以前','5章以前','6章以前','7章以前','8章以前','9章以前','10章以前','11章以前','12章以前','13章以前','0章以降','1章以降','2章以降','3章以降','4章以降','5章以降','6章以降','7章以降','8章以降','9章以降','10章以降','11章以降','12章以降','13章以降','過去','未来','選択結果0','選択結果1','選択結果2','選択結果3']
D = json.load(open('/tmp/recruit_names.json'))['names']
ORDER = 'フォトナ ロン イシエト ガンシン ギルキルス レヒネル シンラ チルネシュ チェイエン クレオブロス ミュソン ヒョウシ ダヤン オルフェウス マーズ スミルノス クレール ジュラ カーラ アウロラ コウカ トロイア イシュマール セントリオン タホウニア マーナ アンナ クラプカ アスワン'.split()
# owner 2026-11-30: Anatolia, Orchel, Bonaventure, Tobias, Ursula, Tialla, Peppe, Fabio, Diego, Sha Lan have no switch (always recruitable)
assert len(ORDER) == 29 and all(p in D for p in ORDER)
KIND = {p: 33 + n for n, p in enumerate(ORDER)}; VAR = {p: '因果報酬_状態_' + NAMES[KIND[p] - 32] for p in ORDER}
# ---- Reward.bin
K = IsFile(open(V + 'Reward.bin', 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return S, x, S.types[x['type']]
S, x, t = inst(); assert x['count'] == 81 and t['rs'] == 0x40
for p in ORDER:
    S, x, t = inst(); rs = t['rs']; cnt = x['count']; rows = x['rows']
    tm = [rows + rs * r for r in range(cnt) if key(K, rows + rs * r) == '迷宮回避'][0]
    gmax = max(struct.unpack_from('<H', K.data, rows + rs * r + 0x16)[0] for r in range(cnt)); end = rows + rs * cnt
    K.insert(end, rs); S, x, t = inst(); rows = x['rows']; tm = [rows + rs * r for r in range(cnt) if key(K, rows + rs * r) == '迷宮回避'][0]
    assert end == rows + rs * cnt
    K.data[end:end + rs] = K.data[tm:tm + rs]
    for sl, v in list(K.ptr.items()):
        if tm <= sl < tm + rs: K.ptr[end + sl - tm] = v; K.slot_order.append(end + sl - tm)
    suf = NAMES[KIND[p] - 32]
    K.set_ptr(end + 8, ('s', suf)); K.labels.append([end, suf]); K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, end + 0x10, cnt); struct.pack_into('<H', K.data, end + 0x16, gmax + 2)
    K.set_ptr(end + 0x20, ('s', 'MATID_Reward_FW_Recruit_%02d' % KIND[p])); K.set_ptr(end + 0x30, ('s', 'MATID_H_Reward_FW_Recruit_%02d' % KIND[p]))
    K.data[end + 0x38] = KIND[p]; K.data[end + 0x39] = 1; K.data[end + 0x3a] = 1; K.data[end + 0x3b] = 0; struct.pack_into('<H', K.data, end + 0x3c, 0)
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + 1)
open(R + 'GameData/Reward.bin', 'wb').write(K.encode())
K = IsFile(open(R + 'GameData/Reward.bin', 'rb').read()); S, x, t = inst(); F = t['fields']
print('Reward rows', x['count'], [(key(K, x['rows'] + 0x40 * r), [cell(K, x['rows'] + 0x40 * r, f) for f in F]) for r in (65, 81, x['count'] - 1)])
KV = IsFile(open(V + 'Reward.bin', 'rb').read()); SV = Schema(KV)
for a, b in zip(Schema(K).inst, SV.inst):
    if a['name'] != '因果報酬':
        ta, tb = Schema(K).types[a['type']], SV.types[b['type']]
        same = all([cell(K, a['rows'] + ta['rs'] * r, f) for f in ta['fields']] == [cell(KV, b['rows'] + tb['rs'] * r, f) for f in tb['fields']] for r in range(a['count']))
        pass; print(' other table', a['name'], a['count'], b['count'], 'identical' if same and a['count'] == b['count'] else 'DIFFERENT')
# ---- Achievement.msbt
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    M, _ = msbtx.load('/home/claude/msg_in/usen/%s/Achievement.msbt.zst' % lang)
    for p in ORDER:
        nm = D[p][lang]
        name = ('Recruit: %s' % nm, '招募：%s' % nm)[li]
        hlp = ('%s can be recruited.\nSwitch OFF to make this unit not recruitable.' % nm, '可招募%s。\n设为OFF后将无法招募。' % nm)[li]
        M.add('MATID_Reward_FW_Recruit_%02d' % KIND[p], name.encode() + b'\0', 'MATID_Reward_DungeonChasePlus')
        M.add('MATID_H_Reward_FW_Recruit_%02d' % KIND[p], hlp.encode() + b'\0', 'MATID_H_Reward_ExpUp')
    out = R + 'Msg/%s/Achievement.msbt.zst' % lang; open(out, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(out); print(lang, len(M.labels), repr(M.texts[M.labels['MATID_Reward_FW_Recruit_35']].decode()), repr(M.texts[M.labels['MATID_H_Reward_FW_Recruit_35']].decode()))
# ---- Hub_000.bin
src = open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0]; ns = {}; exec(src, ns)
Fh = ns['F']; rs, sl = ns['CH']; done = []; skipped = []
for l in list(Fh.labels):
    g = l[1]
    if not isinstance(g, str) or not g.startswith('キャラ'): continue
    try: lo, cnt, b = ns['grp'](g)
    except Exception: continue
    for k in range(cnt):
        o = b + rs * k; pid = ns['s'](o + 32); lab = ns['s'](o + 40)
        if not (lab and lab.endswith('_FW') and pid and pid[4:] in VAR): continue
        sc = ns['get_scripts'](o, sl)
        if any(n == '加入中' and a == [pid[4:]] for n, a in sc): continue          # perch rows of a unit already in the army
        if any(n == '!フラグチェック' and a == [VAR[pid[4:]]] for n, a in sc): done.append((g, lab, 'already')); continue
        if len(sc) >= len(sl): skipped.append((g, lab)); continue
        ns['set_scripts'](o, sl, [('!フラグチェック', [VAR[pid[4:]]])] + sc); done.append((g, lab, len(sc) + 1))
open(ns['P'], 'wb').write(Fh.encode())
print('hub rows gated', len(done), 'no free script slot', skipped)
# ---- Reliance.bin スカウト: the recruit offer itself. スカウト終了フラグ (row +0x38) is the list the scout check 0x911A00
# walks first (0x912020): when every flag in it is set the result is 0x10, the same "Not Recruitable" the game gives
# without the per-person 勧誘 switch. Nothing in the game or the pack used the field. Each of the unit's rows (one
# per route) gets its boon state variable there: state 1 (OFF) -> not recruitable, 0 -> offer as before.
sys.path.insert(0, '/home/claude/work33')
from addrow import set_strlist
RP = R + 'GameData/Reliance.bin'   # live file (cm_recruit.py adds Cleobulus / Myson rows); the field is overwritten, so re-runs are clean
shutil.copy(RP, '/tmp/Reliance.before_switch.bin')
K2 = IsFile(open(RP, 'rb').read()); S2 = Schema(K2); x2 = [q for q in S2.inst if q['name'] == 'スカウト'][0]; t2 = S2.types[x2['type']]
jf = [f[0] for f in t2['fields']].index('スカウト終了フラグ'); off = t2['fields'][jf][3]; assert off == 0x38 and t2['fields'][jf][1] == 'string[]'
cur = None; todo = []
for r in range(x2['count']):
    o = x2['rows'] + t2['rs'] * r; k = key(K2, o)
    if k: cur = k
    if cur and cur[4:] in VAR:
        assert cell(K2, o, t2['fields'][jf]) in ([], [VAR[cur[4:]]]); todo.append((o, VAR[cur[4:]]))
for o, v in todo: set_strlist(K2, o + off, [v])
open(RP, 'wb').write(K2.encode())
K2 = IsFile(open(RP, 'rb').read()); S2 = Schema(K2); x2 = [q for q in S2.inst if q['name'] == 'スカウト'][0]; t2 = S2.types[x2['type']]
KB = IsFile(open('/tmp/Reliance.before_switch.bin', 'rb').read()); SB = Schema(KB); n = d = 0; per = {}
for a_, b_ in zip(S2.inst, SB.inst):
    ta, tb = S2.types[a_['type']], SB.types[b_['type']]; assert a_['count'] == b_['count']
    for r in range(a_['count']):
        ra = [cell(K2, a_['rows'] + ta['rs'] * r, f) for f in ta['fields']]; rb = [cell(KB, b_['rows'] + tb['rs'] * r, f) for f in tb['fields']]
        if ra != rb:
            d += 1; assert a_['name'] == 'スカウト' and [q for i_, q in enumerate(ra) if i_ != jf] == [q for i_, q in enumerate(rb) if i_ != jf]
            per[ra[jf][0]] = per.get(ra[jf][0], 0) + 1
gated = collections.Counter(); cur = None
for r in range(x2['count']):
    o = x2['rows'] + t2['rs'] * r; k = key(K2, o); cur = k or cur
    v = cell(K2, o, t2['fields'][jf])
    if v: gated[(cur, v[0])] += 1
print('rows changed now', d, '| gated rows', sum(gated.values()), 'units', len(gated), 'rows per unit', sorted(set(gated.values())), '| switch units without scout rows', [p for p in VAR if ('PID_' + p, VAR[p]) not in gated])
json.dump({'kind': KIND, 'var': VAR}, open('/home/claude/p1rec/recruit_boons_map.json', 'w'), ensure_ascii=False, indent=1)
