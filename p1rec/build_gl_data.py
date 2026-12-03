"""Eishet and Yanjin as recruits, part 2: learnsets, Person, bonds + scout rows, profile, fast-travel variable,
recruit-allow rows, hub rows."""
import sys, struct, re
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
import msbtx
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
from transplant import Merger
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
S = SK(G + 'Skill.bin'); I = SK(G + 'Item.bin')
MI, _ = msbtx.load('/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/USen/Item.msbt.zst')
def iname(k): 
    l = I.get(k, 0); return MI.texts[MI.labels[l]].split(b'\0')[0].decode() if isinstance(l, str) and l in MI.labels else ''
SPELL = {}
for k in S.rows:
    it = S.get(k, 124)
    if isinstance(it, str) and it in I.rows and iname(it) and re.fullmatch(r'SID_[^\[_（]+', k): SPELL.setdefault(iname(it), k)
sp = lambda n: SPELL[n]
for n in ('Heal', 'Physic', 'Recover', 'Restore', 'Aura', 'Ward'): assert n in SPELL, n
DARK = {n: 'SID_' + n for n in ('ドーラ△', 'スライムB', 'ウォームZ', 'バンシーΘ', 'デスΓ', 'ルナΛ', 'ダークスパイクΤ')}
for v in list(DARK.values()) + ['SID_タナトス', 'SID_ガードスパイク', 'SID_キラースパイク', 'SID_バトルラッシュ', 'SID_曲射', 'SID_豪拳一撃']: assert v in S.rows, v
# ---------------- Growth.bin
K = IsFile(open(G + 'Growth.bin', 'rb').read())
def lid_sheet():
    sc = Schema(K); inst = [i for i in sc.inst if i['name'] == '技能習得'][0]; return inst, sc.types[inst['type']]
inst, t = lid_sheet(); F = t['fields']
def hdr(name):
    inst, _ = lid_sheet()
    for r in range(inst['count']):
        a = inst['rows'] + 48 * r
        if key(K, a) == name: return a
def rows_of(name):
    a = hdr(name); cnt = struct.unpack_from('<H', K.data, a + 0x12)[0]; tg = K.target(a + 0x20)[1]
    return [[cell(K, tg + 72 * i, f) for f in F] for i in range(cnt)]
def build(lid, base, drop_lv, rep, extra, drop_types):
    if hdr(lid) is not None: print(lid, 'exists'); return
    L = []
    for lv, ty, rk, sk, cond in rows_of(base):
        if lv and ty == 0 and rk == 0: continue                 # the base unit's own level rows
        if ty in drop_types: continue
        if (lv, ty, rk) in rep:
            v = rep[(lv, ty, rk)]
            if v is None: continue
            if any(x[:3] == (lv, ty, rk) for x in L): continue
            sk = v
        L.append((lv, ty, rk, sk))
    L = extra[:3] + L + extra[3:]
    inst, _ = lid_sheet(); n = inst['count']; end = inst['rows'] + 48 * n
    ids = []
    for r in range(n):
        a = inst['rows'] + 48 * r; ids.append(struct.unpack_from('<H', K.data, a + 0x16)[0])
        c = struct.unpack_from('<H', K.data, a + 0x12)[0]
        if c:
            tg = K.target(a + 0x20)[1]; ids += [struct.unpack_from('<H', K.data, tg + 72 * i + 0x16)[0] for i in range(c)]
    nid = max(ids) + 1
    src = hdr('LID_カストール'); sub_t = bytes(K.data[K.target(src + 0x20)[1]:K.target(src + 0x20)[1] + 72]); hb = bytes(K.data[src:src + 48])
    K.insert(end, 48)
    for sl in [x for x in K.ptr if end <= x < end + 48]: K.ptr.pop(sl)
    K.data[end:end + 48] = hb
    K.set_ptr(end + 8, ('s', lid)); struct.pack_into('<HHHH', K.data, end + 0x10, n, len(L), 0, nid); nid += 1
    blk = K.append(bytes(72 * len(L)))
    for i, (lv, ty, rk, sk) in enumerate(L):
        o = blk + 72 * i; K.data[o:o + 72] = sub_t
        K.set_ptr(o + 8, ('s', lid)); struct.pack_into('<HHHH', K.data, o + 0x10, i, 1, 1, nid); nid += 1
        struct.pack_into('<BBB', K.data, o + 32, lv, ty, rk); K.set_ptr(o + 40, ('s', sk))
        struct.pack_into('<HH', K.data, o + 56, 0, 8); K.ptr.pop(o + 64, None)
    K.set_ptr(end + 0x20, ('d', blk))
    K.labels.append([end, lid]); K.labels.sort(key=lambda l: l[0])
    inst2, _ = lid_sheet(); struct.pack_into('<H', K.data, inst2['at'] + 0x12, n + 1)
    print(lid, len(L), L)
for v in ('SID_転撃','SID_ハムシン','SID_葬騎の連撃','SID_大物砕き','SID_血風鉄火','SID_瞬撃','SID_命運指揮','SID_命運指揮＋','SID_安全策の号令','SID_強行突破の号令','SID_暴虐の号令','SID_幸運の大防御','SID_強行突破',
          'SID_影詰め','SID_落影の刃','SID_囲いの矢','SID_脚射ち','SID_離脱射撃','SID_奇襲の矢','SID_トリック','SID_白兵の間合い','SID_窮地の回避術','SID_すり抜け','SID_歩行再移動','SID_奇襲','SID_襲撃','SID_駆け抜け','SID_瞬転',
          'SID_FW_近衛','SID_FW_王命','SID_FW_血の代償','SID_FW_血の代償＋','SID_FW_放犬','SID_FW_弄び','SID_FW_弄び＋'): assert v in S.rows, v
build('LID_ギルキルス', 'LID_ライサンダー', None,
      {(0, 1, 5): 'SID_転撃', (0, 1, 7): 'SID_ハムシン', (0, 1, 9): 'SID_葬騎の連撃', (0, 2, 7): 'SID_大物砕き', (0, 2, 9): 'SID_血風鉄火',
       (0, 12, 3): 'SID_命運指揮', (0, 12, 5): 'SID_安全策の号令', (0, 12, 7): 'SID_強行突破の号令', (0, 12, 9): 'SID_命運指揮＋', (0, 12, 11): 'SID_暴虐の号令',
       (0, 10, 11): 'SID_幸運の大防御'},
      [(1, 0, 0, 'SID_FW_近衛'), (20, 0, 0, 'SID_FW_血の代償'), (35, 0, 0, 'SID_FW_血の代償＋'),
       (1, 0, 0, 'SID_FW_王命'), (10, 0, 0, 'SID_強行突破'), (0, 2, 11, 'SID_瞬撃')], set())
build('LID_レヒネル', 'LID_ヌッツォ', None,
      {(0, 0, 5): 'SID_影詰め', (0, 0, 7): 'SID_落影の刃', (0, 3, 3): 'SID_囲いの矢', (0, 3, 5): 'SID_脚射ち', (0, 3, 7): 'SID_離脱射撃', (0, 3, 9): 'SID_奇襲の矢',
       (0, 12, 3): 'SID_トリック', (0, 8, 3): 'SID_白兵の間合い', (0, 8, 5): 'SID_窮地の回避術', (0, 8, 7): 'SID_すり抜け', (0, 8, 11): 'SID_歩行再移動'},
      [(1, 0, 0, 'SID_FW_放犬'), (20, 0, 0, 'SID_FW_弄び'), (35, 0, 0, 'SID_FW_弄び＋'),
       (5, 0, 0, 'SID_駆け抜け'), (10, 0, 0, 'SID_襲撃'), (15, 0, 0, 'SID_瞬転'), (0, 8, 8, 'SID_奇襲')], set())
open(G + 'Growth.bin', 'wb').write(K.encode())
# ---------------- Reliance.bin
R = SK(G + 'Reliance.bin'); t = R.t
keys = [key(R.K, R.i['rows'] + t['rs'] * r) for r in range(R.i['count'])]
def set_u8(k, vals):
    a = R.rows[k] + t['fields'][0][3]; arr = R.K.append(bytes(vals))
    struct.pack_into('<HH', R.K.data, a, len(vals), 1); R.K.set_ptr(a + 8, ('d', arr))
for rid, SPv in (('RID_ギルキルス', {'RID_アスワン': 3}), ('RID_レヒネル', {'RID_ギルキルス': 3})):
    if rid in keys: continue
    old = {k: [int(x, 16) for x in cell(R.K, R.rows[k], t['fields'][0])] for k in keys}
    for k in keys: assert len(old[k]) == len(keys), (k, len(old[k]))
    R.clone('RID_カイ', rid)
    for k in keys: set_u8(k, old[k] + [SPv.get(k, 1)])
    keys.append(rid); set_u8(rid, [0] * len(keys))
R.save(G + 'Reliance.bin'); print('bond table', len(keys), keys[-3:])
K = IsFile(open(G + 'Reliance.bin', 'rb').read())
for pid in ('PID_ギルキルス', 'PID_レヒネル'):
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
# ---------------- Person.bin / Profile.bin
P = SK(G + 'Person.bin')
CFG = {'PID_ギルキルス': dict(no=81, job='JID_ザ・キャバリアー', items=['IID_銀の槍＋３', 'IID_銀の斧＋３'], lid='LID_ギルキルス', rid='RID_ギルキルス',
                         forced=['SID_ギルキルス本人', 'SID_[e]FW_近衛[効果]', 'SID_FW_ucls_ギルキルス', 'SID_[e]FW_ucls_ギルキルス'],
                         ranks={109: 7, 110: 11, 111: 11, 118: 11, 119: 9, 121: 11}, apt=[123, 124, 131, 132, 134], auto=1 | 2 | 4 | 512 | 1024 | 4096),
       'PID_レヒネル': dict(no=82, job='JID_ザ・カラミティ', items=['IID_マーズの闇剣', 'IID_アガゼの弓', 'IID_ヘダグの闇弓'], lid='LID_レヒネル', rid='RID_レヒネル',
                         forced=['SID_FW_ucls_レヒネル', 'SID_[e]FW_ucls_レヒネル'],
                         ranks={109: 11, 112: 11, 113: 5, 117: 11, 121: 7}, apt=[122, 125, 130], auto=1 | 8 | 256 | 4096)}
VG = {'PID_ギルキルス': [78, 60, 24, 54, 24, 54, 78, 24, 36], 'PID_レヒネル': [54, 54, 24, 48, 60, 36, 60, 30, 42]}
for k, c in CFG.items():
    cur = [P.get(k, j) for j in range(87, 96)]
    assert cur in (VG[k], [v + 10 for v in VG[k]]), (k, cur)
    P.num(k, 2, c['no']); P.num(k, 3, 39); P.num(k, 6, 1); P.num(k, 85, 2); P.num(k, 33, 1)
    for j in (34, 35, 38, 39): P.num(k, j, 0)
    P.sptr(k, 7, c['job']); P.strs(k, 11, c['items']); P.sptr(k, 20, c['rid']); P.strs(k, 12, ['LID_汎用', c['lid']])
    P.strs(k, 13, c['forced']); P.strs(k, 14, ['SID_[e]FW_zz_exclpad'])
    for j, v in zip(range(87, 96), VG[k]): P.num(k, j, v + 10)
    for j in range(98, 107): P.num(k, j, 255)
    for j, v in c['ranks'].items(): P.num(k, j, v)
    for j in c['apt']: P.num(k, j, 1)
    P.num(k, 135, c['auto'])
P.save(G + 'Person.bin'); P = SK(G + 'Person.bin'); PN = [f[0] for f in P.F]
for k in CFG: print(k, [(PN[j], P.get(k, j)) for j in range(len(PN)) if P.get(k, j) not in (0, None, [], '') and j not in (8, 9)])
Pr = SK(G + 'Profile.bin'); PF = [f[0] for f in Pr.F]; ix = PF.index
PRC = {'PRF_ギルキルス': ('Gil', {'肉': 3, '魚': 1, '野菜': 0, '甘味': 2, '辛味': 1, '苦味': 0, '珍味': 2}, ['高級品', '宝石', '勲章'], ['鍛錬', '農業'], ['IID_甘いお菓子の小箱'], ['IID_武術訓練用の重り']),
       'PRF_レヒネル': ('Lec', {'肉': 3, '魚': 1, '野菜': 0, '甘味': 0, '辛味': 2, '苦味': 1, '珍味': 2}, ['酒', '女性', '刃物'], ['本', '農業'], ['IID_武術訓練用の重り'], ['IID_甘いお菓子の小箱'])}
for k, (idn, taste, lk, dl, gl, gd) in PRC.items():
    Pr.sptr(k, ix('スカウト紹介文'), 'MID_ScoutInfo_Characteristic_' + idn); Pr.sptr(k, ix('施設会話用識別子'), idn)
    for f, v in taste.items(): Pr.num(k, ix(f), v)
    Pr.strs(k, ix('分類_好'), lk); Pr.strs(k, ix('分類_嫌'), dl); Pr.strs(k, ix('贈り物_好'), gl); Pr.strs(k, ix('贈り物_嫌'), gd)
Pr.save(G + 'Profile.bin')
# ---------------- Variable.bin: fast-travel entry switches on once met (like Long's)
K = IsFile(open(G + 'Variable.bin', 'rb').read()); Sc = Schema(K)
i = [x for x in Sc.inst if x['name'] == '変数'][0]; tt = Sc.types[i['type']]; Fd = tt['fields']; fn = [f[0] for f in Fd]
rowsv = {cell(K, i['rows'] + tt['rs'] * r, Fd[0]): i['rows'] + tt['rs'] * r for r in range(i['count'])}
lon = rowsv['ファストトラベル_ロン']
for nm in ('ギルキルス', 'レヒネル'):
    a = rowsv.get('ファストトラベル_' + nm); print('variable ファストトラベル_' + nm, 'row' if a else 'MISSING', '面識_' + nm in rowsv)
    if a is None: continue
    for f in ('更新', '変化'):
        fd = Fd[fn.index(f)]; K.data[a + fd[3]:a + fd[3] + 1] = K.data[lon + fd[3]:lon + fd[3] + 1]
    fd = Fd[fn.index('条件')]; outer = K.append(bytes(16)); inner = K.append(bytes(16)); K.set_ptr(inner, ('s', '面識_' + nm))
    struct.pack_into('<HH', K.data, outer, 1, 16); K.set_ptr(outer + 8, ('d', inner)); struct.pack_into('<HH', K.data, a + fd[3], 1, 16); K.set_ptr(a + fd[3] + 8, ('d', outer))
    print('   ', [(f[0], cell(K, a, f)) for f in Fd if cell(K, a, f) not in (0, None, [], '')])
print('   long', [(f[0], cell(K, lon, f)) for f in Fd if cell(K, lon, f) not in (0, None, [], '')])
open(G + 'Variable.bin', 'wb').write(K.encode())
# ---------------- Timeline_Com.bin: recruit-allow rows
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; RS = 216
h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
def args(o):
    n = struct.unpack_from('<H', K.data, o + 40)[0]; a = K.target(o + 48)[1]; return [K.target(a + 8 * q)[1] for q in range(n)]
names = [args(b + RS * q)[0] for q in range(c)]; assert names[-1] == 'ロン' or 'ロン' in names
add = [n for n in ('ギルキルス', 'レヒネル') if n not in names]
if add:
    mid = max(struct.unpack_from('<H', K.data, b + RS * q + 0x16)[0] for q in range(c))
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
    nid = max(allids | {mid})
    for j, nm in enumerate(add):
        o = blob + RS * (c + j); nid += 1; struct.pack_into('<H', K.data, o + 0x10, c + j); struct.pack_into('<H', K.data, o + 0x16, nid)
        arr = K.append(bytes(8)); K.set_ptr(arr, ('s', nm)); K.set_ptr(o + 48, ('d', arr))
    struct.pack_into('<H', K.data, h + 0x12, c + len(add)); K.set_ptr(h + 0x20, ('d', blob))
    open(G + 'Timeline_Com.bin', 'wb').write(K.encode())
K = IsFile(open(G + 'Timeline_Com.bin', 'rb').read()); lab = {n: l for l, n in K.labels}; h = lab['メインスカウト許可']; c = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1]
print('allow rows', c, [args(b + RS * q) for q in range(c - 3, c)], [struct.unpack_from('<HHHH', K.data, b + RS * q + 0x10) for q in range(c - 3, c)])
# ---------------- Hub_000.bin: Part 1 Dagsion, Thursdays
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
rs, sl = CH
for pid, lbl, tmpl in (('PID_ギルキルス', 'ギルキルス_FW', 'アンナ_FW'), ('PID_レヒネル', 'レヒネル_FW', 'ディエゴ_FW')):
    if find_rows('キャラ_A1_1部', rs, pid): continue
    a = find_rows('キャラ_A1_1部', rs, tmpl)[0]
    n = append_row('キャラ_A1_1部', rs, a)
    F.ptr.pop(n + 32, None); F.set_ptr(n + 32, ('s', pid)); F.ptr.pop(n + 40, None); F.set_ptr(n + 40, ('s', lbl))
    set_scripts(n, sl, [('曜日指定', ['月']), ('!キャラ配置済', [pid[4:]]), ('自由行動', []), ('月会話', [])])
    print('hub row', lbl)
open(P, 'wb').write(F.encode())
print('ok')
