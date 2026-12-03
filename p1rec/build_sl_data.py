"""Solel / Lyrah as NG+ recruits, part 2 (owner 2026-12-02): learn sets, bonds + scout rows, Person, Profile, variables
(FW_周回 NG+ flag, Lyrah's fast travel), recruit-allow rows, Part 1 Dagsion hub rows (daily, only while FW_周回 is set).
Backups: p1rec/bak_sl/. Re-run safe (each part skips what already exists)."""
import sys, os, struct, shutil
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
BK = '/home/claude/p1rec/bak_sl/'; os.makedirs(BK, exist_ok=True)
for f in ('Growth.bin', 'Reliance.bin', 'Person.bin', 'Profile.bin', 'Variable.bin', 'Timeline_Com.bin', 'HubDispos/Hub_000.bin'):
    d = BK + f.replace('/', '_')
    if not os.path.exists(d): shutil.copy(G + f, d)
S = SK(G + 'Skill.bin')
# ---------------- Growth.bin (learn sets; builder from build_pair_data.py)
exec(open('/tmp/lidpart.py').read())
H, PH = 'SID_ライブ', 'SID_リブロー'
WHITE = [(0, 0, 0, H), (0, 6, 3, PH), (0, 6, 3, 'SID_エンジェル'), (0, 6, 5, 'SID_レスト'), (0, 6, 5, 'SID_マジックシールド'),
         (0, 6, 5, 'SID_スターライト'), (0, 6, 7, 'SID_リカバー'), (0, 6, 7, 'SID_バリアー'), (0, 6, 7, 'SID_リジェイア'),
         (0, 6, 7, 'SID_フリーズ'), (0, 6, 9, 'SID_リザーブ'), (0, 6, 9, 'SID_レスキュー'), (0, 6, 9, 'SID_エマージス'),
         (0, 6, 9, 'SID_オーラ'), (0, 6, 11, 'SID_ワープ'), (0, 6, 11, 'SID_タナトス')]
BLACK = [(0, 5, 3, 'SID_ボルガノン'), (0, 5, 3, 'SID_バンシーΘ'), (0, 5, 3, 'SID_ルナΛ'), (0, 5, 5, 'SID_アイスブレード'),
         (0, 5, 5, 'SID_デスΓ'), (0, 5, 5, 'SID_エクスカリバー'), (0, 5, 7, 'SID_アロー'), (0, 5, 7, 'SID_トロン'),
         (0, 5, 7, 'SID_サンダーストーム'), (0, 5, 9, 'SID_アグネアの矢'), (0, 5, 11, 'SID_フィンブルの夜'), (0, 5, 11, 'SID_FW_溺者の軍勢')]
for x in WHITE + BLACK: assert x[3] in S.rows, x
build('LID_ソレル', 'LID_アウロラ', None, {},
      [(20, 0, 0, 'SID_FW_預兆'), (35, 0, 0, 'SID_FW_預兆＋'), WHITE[0]] + WHITE[1:], {6})
build('LID_ライラー', 'LID_スミルノス', None, {(0, 0, 0): None},
      [(20, 0, 0, 'SID_FW_傀儡糸'), (35, 0, 0, 'SID_FW_傀儡糸＋'), BLACK[0]] + BLACK[1:], {5})
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---------------- Reliance.bin: bond table (+2), scout rows (Anna's)
R = SK(G + 'Reliance.bin'); t = R.t
keys = [key(R.K, R.i['rows'] + t['rs'] * r) for r in range(R.i['count'])]
def set_u8(k, vals):
    a = R.rows[k] + t['fields'][0][3]; arr = R.K.append(bytes(vals))
    struct.pack_into('<HH', R.K.data, a, len(vals), 1); R.K.set_ptr(a + 8, ('d', arr))
SOL_P = ['RID_フォトナ', 'RID_アンナ', 'RID_イシュマール', 'RID_アウロラ', 'RID_ジュラ', 'RID_マーズ', 'RID_スミルノス', 'RID_カーラ', 'RID_クレール']
LYR_P = ['RID_ディートリヒ', 'RID_マーナ', 'RID_ヒョウシ', 'RID_イシエト', 'RID_コウカ', 'RID_シンラ', 'RID_ガンシン']
for r_ in SOL_P + LYR_P: assert r_ in keys, r_
for rid, SPv in (('RID_ソレル', {k: 3 for k in SOL_P}), ('RID_ライラー', {k: 3 for k in LYR_P})):
    if rid in keys: continue
    old = {k: [int(x, 16) for x in cell(R.K, R.rows[k], t['fields'][0])] for k in keys}
    for k in keys: assert len(old[k]) == len(keys), (k, len(old[k]))
    R.clone('RID_カイ', rid)
    for k in keys: set_u8(k, old[k] + [SPv.get(k, 1)])
    keys.append(rid); set_u8(rid, [0] * len(keys))
R.save(G + 'Reliance.bin'); print('bond table', len(keys), keys[-3:])
K = IsFile(open(G + 'Reliance.bin', 'rb').read())
for pid in ('PID_ソレル', 'PID_ライラー'):
    sc = Schema(K); si = [i for i in sc.inst if i['name'] == 'スカウト'][0]; st = sc.types[si['type']]; rs = st['rs']
    cur = None; anna = []; have = False; ids = []
    for r in range(si['count']):
        o = si['rows'] + rs * r; k = key(K, o); cur = k or cur
        ids.append(struct.unpack_from('<H', K.data, o + 0x16)[0])
        if cur == 'PID_アンナ': anna.append(o)
        if cur == pid: have = True
    if have: continue
    n = si['count']; end = si['rows'] + rs * n; K.insert(end, rs * len(anna)); mg = Merger(K, K)
    for j, so in enumerate(anna):
        o = end + rs * j; mg.copy_bytes(so, o, rs); K.ptr.pop(o + 8, None)
        if j == 0: K.set_ptr(o + 8, ('s', pid)); K.labels.append([o, pid])
        struct.pack_into('<H', K.data, o + 0x10, n + j); struct.pack_into('<H', K.data, o + 0x16, max(ids) + 1 + j)
    K.labels.sort(key=lambda l: l[0])
    sc = Schema(K); si2 = [i for i in sc.inst if i['name'] == 'スカウト'][0]; struct.pack_into('<H', K.data, si2['at'] + 0x12, n + len(anna))
    print('scout rows', pid, len(anna))
open(G + 'Reliance.bin', 'wb').write(K.encode())
# ---------------- Person.bin
P = SK(G + 'Person.bin'); PN = [f[0] for f in P.F]
CFG = {'PID_ソレル': dict(no=90, job='JID_ザ・トライデント', items=['IID_ソレルの輝槍_SCXX_08'], lid='LID_ソレル', rid='RID_ソレル',
                       forced=['SID_預言者の天冠', 'SID_血印持ち', 'SID_汚染無効', 'SID_[e]FW_Solel_herald', 'SID_FW_ucls_ソレル', 'SID_[e]FW_ucls_ソレル'],
                       ranks={110: 11, 114: 5, 115: 11, 117: 11, 121: 11}, apt=[123, 128, 130, 134], auto=2 | 32 | 64 | 256 | 4096,
                       grow=[50, 40, 55, 50, 45, 60, 35, 55, 60], base=[25, 9, 9, 8, 8, 10, 7, 9, 10]),
       'PID_ライラー': dict(no=91, job='JID_ジ・アヴァタール', items=['IID_傷薬'], lid='LID_ライラー', rid='RID_ライラー',
                       forced=['SID_冥府値', 'SID_無明の天冠', 'SID_血印持ち', 'SID_[e]FW_Lyrah_veil', 'SID_FW_ucls_ライラー', 'SID_[e]FW_ucls_ライラー'],
                       ranks={109: 7, 114: 11, 115: 5, 117: 11, 121: 11}, apt=[122, 127, 130, 134], auto=1 | 32 | 64 | 256 | 4096, grow=None, base=[28, 9, 8, 7, 7, 7, 8, 3, 7])}   # base = her Part 3 human boss row (game)
VG_LYR = [66, 54, 54, 66, 54, 30, 54, 42, 30]
for k, c in CFG.items():
    for x in c['forced'] + [c['job']] + c['items']: assert x in S.rows or x.startswith(('JID_', 'IID_')), x
    cur = [P.get(k, j) for j in range(87, 96)]
    P.num(k, 2, c['no']); P.num(k, 3, 39); P.num(k, 6, 1); P.num(k, 85, 2); P.num(k, 33, 1)
    for j in (34, 35, 38, 39): P.num(k, j, 0)
    P.sptr(k, 7, c['job']); P.strs(k, 11, c['items']); P.sptr(k, 20, c['rid']); P.strs(k, 12, ['LID_汎用', c['lid']])
    P.strs(k, 13, c['forced']); P.strs(k, 14, ['SID_[e]FW_zz_exclpad'])
    for j in (8, 9): P.strs(k, j, P.get('PID_イシエト', j))
    g = c['grow'] or [60, 20, 80, 55, 55, 40, 35, 75, 80]   # Lyrah: owner 2026-12-02 rebalance, total 500, high Mag / Res / Cha
    for j, v in zip(range(87, 96), g): P.num(k, j, v)
    for j in range(98, 107): P.num(k, j, 255)
    for j in range(109, 122): P.num(k, j, c['ranks'].get(j, 0))
    for j in range(122, 135): P.num(k, j, 1 if j in c['apt'] else 0)
    P.num(k, 135, c['auto'])
    for j, v in zip(range(41, 50), c['base']): P.num(k, j, v)
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin')
for k in CFG: print(k, [(PN[j], P.get(k, j)) for j in range(len(PN)) if P.get(k, j) not in (0, None, [], '') and j not in (8, 9)])
# ---------------- Profile.bin
Pr = SK(G + 'Profile.bin'); PF = [f[0] for f in Pr.F]; ix = PF.index
PRC = {'PRF_ソレル': ('Sol', {'肉': 1, '魚': 2, '野菜': 1, '甘味': 1, '辛味': 0, '苦味': 2, '珍味': 1}, ['高級品', '読書'], ['騒音'], ['IID_旅の老師の口伝録'], ['IID_武術訓練用の重り']),
       'PRF_ライラー': ('Lyr', {'肉': 2, '魚': 1, '野菜': 0, '甘味': 2, '辛味': 1, '苦味': 0, '珍味': 3}, ['高級品', '甘味'], ['鍛錬', '農業'], ['IID_甘いお菓子の小箱'], ['IID_武術訓練用の重り'])}
cats = set()
for k in Pr.rows:
    if k:
        for f in ('分類_好', '分類_嫌'): cats |= set(Pr.get(k, ix(f)) or [])
for k, (idn, taste, lk, dl, gl, gd) in PRC.items():
    lk = [x for x in lk if x in cats]; dl = [x for x in dl if x in cats]
    Pr.sptr(k, ix('スカウト紹介文'), 'MID_ScoutInfo_Characteristic_' + idn); Pr.sptr(k, ix('施設会話用識別子'), idn)
    for f, v in taste.items(): Pr.num(k, ix(f), v)
    Pr.strs(k, ix('分類_好'), lk); Pr.strs(k, ix('分類_嫌'), dl); Pr.strs(k, ix('贈り物_好'), gl); Pr.strs(k, ix('贈り物_嫌'), gd)
    print(k, 'likes', lk, 'dislikes', dl)
Pr.save(G + 'Profile.bin')
# ---------------- Variable.bin: FW_周回 (NG+ flag written by code), Lyrah's fast travel like Long's
K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K)
i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']; fn = [f[0] for f in Fd]
rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
if 'FW_周回' not in rowsv:
    src = rowsv['拠点_開封_FW_音声記録_001']; n = i['count']; end = i['rows'] + tt['rs'] * n
    K.insert(end, tt['rs']); mg = Merger(K, K); mg.copy_bytes(src if src < end else src + tt['rs'], end, tt['rs'])
    K.ptr.pop(end + Fd[0][3], None); K.set_ptr(end + Fd[0][3], ('s', 'FW_周回'))
    ids = [struct.unpack_from('<H', K.data, i['rows'] + tt['rs'] * r + 0x16)[0] for r in range(n)]
    struct.pack_into('<H', K.data, end + 0x10, n); struct.pack_into('<H', K.data, end + 0x16, max(ids) + 1)
    Sc = Schema(K); i2 = [x for x in Sc.inst if x['name'] == '変数'][0]; struct.pack_into('<H', K.data, i2['at'] + 0x12, n + 1)
    open(G + 'Variable.bin', 'wb').write(K.encode()); K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K)
    i = [x for x in Sc.inst if x['name'] == '変数'][0]
    rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
print('FW_周回', [(f[0], cell(K, rowsv['FW_周回'], f)) for f in Fd if cell(K, rowsv['FW_周回'], f) not in (0, None, [], '')])
lon = rowsv['ファストトラベル_ロン']; a = rowsv['ファストトラベル_ライラー']
if not cell(K, a, Fd[fn.index('条件')]):
    for f in ('更新', '変化'):
        fd = Fd[fn.index(f)]; K.data[a + fd[3]:a + fd[3] + 1] = K.data[lon + fd[3]:lon + fd[3] + 1]
    fd = Fd[fn.index('条件')]; outer = K.append(bytes(16)); inner = K.append(bytes(16)); K.set_ptr(inner, ('s', '面識_ライラー'))
    struct.pack_into('<HH', K.data, outer, 1, 16); K.set_ptr(outer + 8, ('d', inner)); struct.pack_into('<HH', K.data, a + fd[3], 1, 16); K.set_ptr(a + fd[3] + 8, ('d', outer))
print('FT Lyrah', [(f[0], cell(K, a, f)) for f in Fd if cell(K, a, f) not in (0, None, [], '')])
open(G + 'Variable.bin', 'wb').write(K.encode())
# ---------------- Timeline_Com.bin: recruit-allow rows (Long's row as template)
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; RS = 216
h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
def args(o):
    n = struct.unpack_from('<H', K.data, o + 40)[0]; a = K.target(o + 48)[1]; return [K.target(a + 8 * q)[1] for q in range(n)]
names = [args(b + RS * q)[0] for q in range(c)]
add = [n for n in ('ソレル', 'ライラー') if n not in names]
if add:
    allids = set()
    for l, n in K.labels:
        try:
            cc = struct.unpack_from('<H', K.data, l + 0x12)[0]; bb = K.target(l + 0x20)[1]
            allids |= {struct.unpack_from('<H', K.data, bb + RS * q + 0x16)[0] for q in range(cc)}
        except Exception: pass
    old = [(bytes(K.data[b + RS * q:b + RS * (q + 1)]), {r: K.ptr[b + RS * q + r] for r in range(0, RS, 8) if (b + RS * q + r) in K.ptr}) for q in range(c)]
    lq = names.index('ロン'); blob = K.append(bytes(RS * (c + len(add))))
    for q, (raw, ptrs) in enumerate(old + [old[lq]] * len(add)):
        o = blob + RS * q; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    nid = max(allids)
    for j, nm in enumerate(add):
        o = blob + RS * (c + j); nid += 1; struct.pack_into('<H', K.data, o + 0x10, c + j); struct.pack_into('<H', K.data, o + 0x16, nid)
        arr = K.append(bytes(8)); K.set_ptr(arr, ('s', nm)); K.set_ptr(o + 48, ('d', arr))
    struct.pack_into('<H', K.data, h + 0x12, c + len(add)); K.set_ptr(h + 0x20, ('d', blob))
    open(G + 'Timeline_Com.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
print('allow rows', c, [args(b + RS * q) for q in range(c - 3, c)])
# ---------------- Hub_000.bin: Part 1 Dagsion, daily, only with FW_周回 (NG+), spots checked free
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
rs, sl = CH
def spot_of(group, pid, x):
    lo2, cnt, bb = grp(group)
    r_ = [bb + rs * q for q in range(cnt) if s(bb + rs * q + 32) == pid and abs(struct.unpack_from('<f', F.data, bb + rs * q + 80)[0] - x) < 0.1]
    assert len(r_) == 1, (group, pid, r_); return bytes(F.data[r_[0] + 80:r_[0] + 96])
SPOT = {'PID_ソレル': spot_of('キャラXXX_A1_3部', 'PID_モブ_男性神官1', 23.8), 'PID_ライラー': spot_of('キャラISM_A1_3部', 'PID_カイ', 126.5)}
for pid, lbl in (('PID_ソレル', 'ソレル_FW'), ('PID_ライラー', 'ライラー_FW')):
    if find_rows('キャラ_A1_1部', rs, lbl): continue
    a = find_rows('キャラ_A1_1部', rs, 'ロン_FW')[0]
    n = append_row('キャラ_A1_1部', rs, a)
    F.ptr.pop(n + 32, None); F.set_ptr(n + 32, ('s', pid)); F.ptr.pop(n + 40, None); F.set_ptr(n + 40, ('s', lbl))
    F.data[n + 80:n + 96] = SPOT[pid]
    set_scripts(n, sl, [('フラグチェック', ['FW_周回']), ('!キャラ配置済', [pid[4:]]), ('自由行動', []), ('月会話', [])])
    print('hub row', lbl, [round(v, 1) for v in struct.unpack_from('<4f', F.data, n + 80)], get_scripts(n, sl))
open(P, 'wb').write(F.encode())
print('ok')
