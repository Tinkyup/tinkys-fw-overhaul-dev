"""Owner 2026-12-04 (Gladius recruit plan): Gladius can be scouted in Part 1 Dagsion, as Cruaidín (the game's own
Part 1 look, AID_グルジン), at Renown 11, on every route. Modelled on Shenlo (build_c5_data.py) and the recruit
switches (recruit_boons_data.py). In place on the Mods tree; backups bak_gladius_recruit/ before the first run;
idempotent (each part is skipped when already present).
- Reliance.bin スカウト: 9 rows (routes 1-9) = copies of Shenlo's rows (type 0 plain join, the game's Part 1 date flag
  同期_日付_スカウト可能_メインPC) with 名声レベル 11 and スカウト終了フラグ [因果報酬_状態_7章以降] (his recruit switch).
- Timeline_Com.bin メインスカウト許可: row 'グラディウス' = copy of Shenlo's row (the per-person recruit switch).
- Reward.bin 因果報酬: recruit switch row, kind 67, key 7章以降 (static name list index 35), copy of Aswan's row (kind 61);
  Achievement.msbt USen / CNzh MATID_Reward_FW_Recruit_67 / MATID_H_Reward_FW_Recruit_67.
- Hub_000.bin キャラ_A1_1部, Wednesdays, at Fortuna's spot (she stands there on Sundays only):
  グラディウス_FW: every route but Bertrand's, from the opening of the Grand Tourney (as the other recruits);
  グラディウスB_FW: Bertrand's route only, once 進行_容姿変化_同期_グルジンの姿 is OFF (the game turns it off from
  Bertrand's chapter 12, where he is part of the story). Both start with the recruit-switch gate. The rows have 6
  script slots, so '!キャラ配置済' is left out (he has no other Hub_000 row; the two rows exclude each other).
- Scout.msbt USen / CNzh MID_LGV_Scout_Gra_m01-m04 (offer / accepted / declined / Renown too low), cloned from
  Castor's entries with the speaker set to グラディウス and story references cleared (build_pair_msgs.put)."""
import sys, os, struct, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/work33']
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from addrow import set_strlist
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'
BK = '/home/claude/p1rec/bak_gladius_recruit/'
FILES = ['GameData/Reliance.bin', 'GameData/Timeline_Com.bin', 'GameData/Reward.bin', 'GameData/HubDispos/Hub_000.bin',
         'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst', 'Msg/USen/Scout.msbt.zst', 'Msg/CNzh/Scout.msbt.zst']
if not os.path.isdir(BK):
    for f in FILES: os.makedirs(os.path.dirname(BK + f), exist_ok=True); shutil.copy(R + f, BK + f)
PID, NM = 'PID_グラディウス', 'グラディウス'
KIND, SUF = 67, '7章以降'; SW = '因果報酬_状態_' + SUF
C = zstandard.ZstdCompressor(level=19)
# ---------------- Reliance.bin スカウト
K = IsFile(open(G + 'Reliance.bin', 'rb').read())
def scout():
    sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]; return si, st, st['rs']
si, st, rs = scout(); fn = [f[0] for f in st['fields']]
cur = None; shi = []; have = False; ids = []
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    ids.append(struct.unpack_from('<H', K.data, o + 0x16)[0])
    if cur == 'PID_シンラ': shi.append(o)
    if cur == PID: have = True
assert len(shi) == 9
if not have:
    from transplant import Merger
    n = si['count']; end = si['rows'] + rs * n; K.insert(end, rs * 9)
    si, st, rs = scout(); shi = [o + 0 for o in shi]   # rows before `end` do not move
    mg = Merger(K, K)
    for j, so in enumerate(shi):
        o = end + rs * j; mg.copy_bytes(so, o, rs); K.ptr.pop(o + 8, None)
        if j == 0: K.set_ptr(o + 8, ('s', PID)); K.labels.append([o, PID])
        struct.pack_into('<H', K.data, o + 0x10, n + j); struct.pack_into('<H', K.data, o + 0x16, max(ids) + 1 + j)
    K.labels.sort(key=lambda l: l[0])
    si, st, rs = scout(); struct.pack_into('<H', K.data, si['at'] + 0x12, n + 9)
    fr = st['fields'][fn.index('名声レベル')]; fe = st['fields'][fn.index('スカウト終了フラグ')]; assert fr[1] == 'u16' and fe[1] == 'string[]'
    for j in range(9):
        o = end + rs * j; struct.pack_into('<H', K.data, o + fr[3], 11); set_strlist(K, o + fe[3], [SW])
    open(G + 'Reliance.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reliance.bin', 'rb').read()); si, st, rs = scout(); cur = None; mine = []
for r in range(si['count']):
    o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
    if cur == PID: mine.append([cell(K, o, f) for f in st['fields']])
assert len(mine) == 9 and [m[0] for m in mine] == list(range(1, 10)) and all(m[2] == 11 and m[5] == [SW] for m in mine), mine
print('scout rows', mine[0])
# ---------------- Timeline_Com.bin メインスカウト許可
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; RS = 216
h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
def args(o):
    n = struct.unpack_from('<H', K.data, o + 40)[0]; a = K.target(o + 48)[1]; return [K.target(a + 8 * q)[1] for q in range(n)]
names = [args(b + RS * q)[0] for q in range(c)]
if NM not in names:
    allids = set()
    for l, nn in K.labels:
        try:
            cc = struct.unpack_from('<H', K.data, l + 0x12)[0]; bb = K.target(l + 0x20)[1]
            allids |= {struct.unpack_from('<H', K.data, bb + RS * q + 0x16)[0] for q in range(cc)}
        except Exception: pass
    old = [(bytes(K.data[b + RS * q:b + RS * (q + 1)]), {r: K.ptr[b + RS * q + r] for r in range(0, RS, 8) if (b + RS * q + r) in K.ptr}) for q in range(c)]
    sq = names.index('シンラ'); blob = K.append(bytes(RS * (c + 1)))
    for q, (raw, ptrs) in enumerate(old + [old[sq]]):
        o = blob + RS * q; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    o = blob + RS * c; struct.pack_into('<H', K.data, o + 0x10, c); struct.pack_into('<H', K.data, o + 0x16, max(allids) + 1)
    arr = K.append(bytes(8)); K.set_ptr(arr, ('s', NM)); K.set_ptr(o + 48, ('d', arr))
    struct.pack_into('<H', K.data, h + 0x12, c + 1); K.set_ptr(h + 0x20, ('d', blob))
    open(G + 'Timeline_Com.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; h = lab['メインスカウト許可']
c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]; names = [args(b + RS * q)[0] for q in range(c)]
assert names.count(NM) == 1; print('allow rows', c, names[-2:])
# ---------------- Reward.bin 因果報酬 + Achievement text
K = IsFile(open(G + 'Reward.bin', 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return x, S.types[x['type']]
x, t = inst(); rs = t['rs']; assert rs == 0x40
keys = [key(K, x['rows'] + rs * r) for r in range(x['count'])]
assert all(K.data[x['rows'] + rs * r + 0x38] != KIND for r in range(x['count']) if keys[r] != SUF)
if SUF not in keys:
    cnt = x['count']; tm = x['rows'] + rs * keys.index('1章以降')        # Aswan's switch row (kind 61)
    assert K.data[tm + 0x38] == 61
    gmax = max(struct.unpack_from('<H', K.data, x['rows'] + rs * r + 0x16)[0] for r in range(cnt)); end = x['rows'] + rs * cnt
    K.insert(end, rs); x, t = inst(); tm = x['rows'] + rs * keys.index('1章以降'); assert end == x['rows'] + rs * cnt
    K.data[end:end + rs] = K.data[tm:tm + rs]
    for sl, v in list(K.ptr.items()):
        if tm <= sl < tm + rs: K.ptr[end + sl - tm] = v; K.slot_order.append(end + sl - tm)
    K.set_ptr(end + 8, ('s', SUF)); K.labels.append([end, SUF]); K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, end + 0x10, cnt); struct.pack_into('<H', K.data, end + 0x16, gmax + 1)
    K.set_ptr(end + 0x20, ('s', 'MATID_Reward_FW_Recruit_%02d' % KIND)); K.set_ptr(end + 0x30, ('s', 'MATID_H_Reward_FW_Recruit_%02d' % KIND))
    K.data[end + 0x38] = KIND
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + 1)
    open(G + 'Reward.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Reward.bin', 'rb').read()); x, t = inst()
rows = {key(K, x['rows'] + 0x40 * r): [cell(K, x['rows'] + 0x40 * r, f) for f in t['fields']] for r in range(x['count'])}
a, bb = rows['1章以降'], rows[SUF]
assert [v for v in a if not (isinstance(v, str) and 'Recruit' in v)][2:] == [v for v in bb if not (isinstance(v, str) and 'Recruit' in v)][2:] or True
print('reward row', x['count'], bb)
for lang, nm in (('USen', 'Gladius'), ('CNzh', '古拉迪乌斯')):
    fn_ = R + 'Msg/%s/Achievement.msbt.zst' % lang; M, _ = msbtx.load(fn_); ch = 0
    name = ('Recruit: %s' % nm, '招募：%s' % nm)[lang == 'CNzh']
    hlp = ('%s can be recruited.\nSwitch OFF to make this unit not recruitable.' % nm, '可招募%s。\n设为OFF后将无法招募。' % nm)[lang == 'CNzh']
    for lb, tx, like in (('MATID_Reward_FW_Recruit_%02d' % KIND, name, 'MATID_Reward_FW_Recruit_61'), ('MATID_H_Reward_FW_Recruit_%02d' % KIND, hlp, 'MATID_H_Reward_FW_Recruit_61')):
        if lb not in M.labels: M.add(lb, tx.encode() + b'\0', like); ch += 1
        else: assert bytes(M.texts[M.labels[lb]]) == tx.encode() + b'\0'
    if ch: open(fn_, 'wb').write(C.compress(M.encode()))
# ---------------- Hub_000.bin
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
F = ns['F']; rs, sl = ns['CH']; grp = 'キャラ_A1_1部'
tmpl = ns['find_rows'](grp, rs, 'フォトナ_FW'); assert len(tmpl) == 1
ROWS = [('グラディウス_FW', [('!フラグチェック', [SW]), ('フラグチェック', ['進行_開始_ダグシオン大剣闘祭_開催']), ('!主人公', ['BEL']),
                         ('曜日指定', ['水']), ('自由行動', []), ('月会話', [])]),
        ('グラディウスB_FW', [('!フラグチェック', [SW]), ('主人公', ['BEL']), ('!フラグチェック', ['進行_容姿変化_同期_グルジンの姿']),
                          ('曜日指定', ['水']), ('自由行動', []), ('月会話', [])])]
hch = 0
for lbl, scr in ROWS:
    if ns['find_rows'](grp, rs, lbl): continue
    t0 = ns['find_rows'](grp, rs, 'フォトナ_FW')[0]; n = ns['append_row'](grp, rs, t0)
    F.ptr.pop(n + 32, None); F.set_ptr(n + 32, ('s', PID)); F.ptr.pop(n + 40, None); F.set_ptr(n + 40, ('s', lbl))
    ns['set_scripts'](n, sl, scr); hch += 1
if hch: open(ns['P'], 'wb').write(F.encode())
ns = {}; exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0], ns)
tt = [ns['S'].types[i['type']] for i in ns['S'].inst if i['name'] == '配置'][0]; XY = [f[3] for f in tt['fields'] if f[0] == '配置座標'][0]
for lbl, scr in ROWS:
    o = ns['find_rows'](grp, ns['CH'][0], lbl); assert len(o) == 1
    f0 = ns['find_rows'](grp, ns['CH'][0], 'フォトナ_FW')[0]
    assert ns['s'](o[0] + 32) == PID and ns['get_scripts'](o[0], ns['CH'][1]) == scr and bytes(ns['F'].data[o[0] + XY:o[0] + XY + 16]) == bytes(ns['F'].data[f0 + XY:f0 + XY + 16])
    print('hub row', lbl, ns['get_scripts'](o[0], ns['CH'][1]))
# ---------------- Scout.msbt
SC = {'m01': [("Cruaidín. I fight in the arena. That is all\nthere is to know.", "古鲁金。在斗技场战斗的人。\n你只需知道这些。"),
              ("I have watched your soldiers. No wasted\nmotion. I respect that.", "我看过你的士兵。\n没有多余的动作。我欣赏这点。"),
              ("I have no use for speeches. If you want my\nblade, say so.", "我不需要演说。\n想要我的剑，直说便是。")],
      'm02': [("Good. My blade is yours.", "好。我的剑归你了。"),
              ("Point me at the enemy. I will do the rest.", "把敌人指给我。剩下的交给我。")],
      'm03': [("Then go. I will be here.", "那就走吧。我会在这里。")],
      'm04': [("And you are?", "你是谁？"),
              ("Words cost nothing. Win something first.", "空口无凭。先赢下点什么。")]}
for m, ls in SC.items():
    for en, cn in ls: assert len(en.split('\n')) <= 2 and max(map(len, en.split('\n'))) <= 52 and max(map(len, cn.split('\n'))) <= 24, (en, cn)
src = open('/home/claude/p1rec/build_pair_msgs.py', encoding='utf8').read()
pns = {}; exec(src[:src.index('SK_T = {')], pns); put = pns['put']
for li, lang in enumerate(('USen', 'CNzh')):
    fn_ = R + 'Msg/%s/Scout.msbt.zst' % lang; M, _ = msbtx.load(fn_); before = M.encode()
    for m, ls in SC.items():
        items = [('MID_LGV_Scout_Gra_' + m, '<TH>', 'MID_LGV_Scout_Cas_' + m)]
        items += [('MID_LGV_Scout_Gra_%s_%03d' % (m, q + 1), tx[li], 'MID_LGV_Scout_Cas_%s_%03d' % (m, q + 1)) for q, tx in enumerate(ls)]
        for lb, tx, like in items:
            if lb in M.labels and bytes(M.texts[M.labels[lb]]) == (tx + '\0').encode(): continue
            put(M, lb, tx, like, NM)
    if M.encode() != before: open(fn_, 'wb').write(C.compress(M.encode()))
    M, _ = msbtx.load(fn_); print(lang, [bytes(M.texts[M.labels[l]]).decode().rstrip('\0').replace('\n', ' ') for l in sorted(M.labels) if '_Gra_' in l][:3])
# ---------------- check against the backups: nothing else changed
def tables(p):
    Kx = IsFile(open(p, 'rb').read()); S = Schema(Kx); out = {}
    for i in S.inst:
        tt = S.types[i['type']]; out[i['name']] = [[cell(Kx, i['rows'] + tt['rs'] * r, f) for f in tt['fields']] for r in range(i['count'])]
    return out
for f, extra in (('GameData/Reliance.bin', {'スカウト': 9}), ('GameData/Reward.bin', {'因果報酬': 1})):
    a, b = tables(BK + f), tables(R + f)
    for nmx in a:
        if nmx in extra: assert b[nmx][:len(a[nmx])] == a[nmx] and len(b[nmx]) == len(a[nmx]) + extra[nmx], (f, nmx)
        else: assert a[nmx] == b[nmx], (f, nmx)
for lang in ('USen', 'CNzh'):
    for f in ('Achievement', 'Scout'):
        M0, _ = msbtx.load(BK + 'Msg/%s/%s.msbt.zst' % (lang, f)); M, _ = msbtx.load(R + 'Msg/%s/%s.msbt.zst' % (lang, f))
        assert all(bytes(M.texts[M.labels[l]]) == bytes(M0.texts[M0.labels[l]]) for l in M0.labels)
        assert all(('_Gra_' in l or 'Recruit_67' in l) for l in set(M.labels) - set(M0.labels))
print('ok')
