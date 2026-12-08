"""Owner 2026-12-08: "create new ways to remove miasma like Eshmel's blaze arts"; "1. keep vanilla 2. A yes add; B No; C yes; D yes (... fortify?)".
Miasma itself and Restore are unchanged.
Game code: when a unit's action ends (0x7641A0), every row of its full skill list (+0x6F0, permanent and temporary) with タイミング 21 goes to
0x91ACC0, which places the row's 配置地形 in its 効果範囲 around the unit; no 寿命 = always. Temporary ones (周期 08) run out after that. The game's own
row is SID_行動後瘴気消滅 (TID_瘴気消滅, RID_範囲２), granted by the four Overblaze Awakenings.
A. 115 rows (Blaze Arts and gambits) place TID_瘴気消滅 on their area: their help gets 'Clears miasma.'. A text shared by a Blaze Art's normal and
   Overblaze row gets 'In Overblaze, clears miasma.' (the normal row doesn't). Gambit texts shared with battalions' gambits that don't clear it: the
   clearing rows get their own label <label>_FWMz. Texts without room are skipped (printed).
C. SID_[e]FW_瘴気払い (copy without 周期 / 寿命, hidden) in 強制スキル of PID_ソレル and PID_オルフェウス; line added to their display abilities
   (texts also in hidden_display_data.py).
D. IID_FW_瘴気払いの水 'Purifying Water' (copy of Pure Water) grants SID_FW_瘴気払いの水効果 (copy of the game's row with a name) through the item routine
   0x8BA440 -> 0x6CC220. 発動エフェクト Reserve_RodCircle_Start: Fortify's, played by the same routine (0x96D920) as Fortify's own (0x7B7E98).
   Sold by 帝都ダグシオン_道具屋, ['3部'], 500, unlimited.
Backups bak_miasma/ (first run). Idempotent. Runs skill_tiers_fix.py, check_class_abilities.py, skill_loop_check.py."""
import sys, os, re, struct, shutil, subprocess, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import msbtx
from sk import SK
from isfile import IsFile; from isschema import Schema; from dump import cell, key
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; G = R + 'GameData/'; BK = '/home/claude/p1rec/bak_miasma/'; os.makedirs(BK, exist_ok=True)
FS = ['GameData/Skill.bin', 'GameData/Person.bin', 'GameData/Item.bin'] + ['Msg/%s/%s.msbt.zst' % (l, t) for l in ('USen', 'CNzh') for t in ('Skill', 'Item')]
bk = lambda f: BK + f.replace('/', '_')
for f in FS:
    if not os.path.exists(bk(f)): shutil.copy(R + f, bk(f))
CLR, W2, PERM, IID = 'SID_行動後瘴気消滅', 'SID_FW_瘴気払いの水効果', 'SID_[e]FW_瘴気払い', 'IID_FW_瘴気払いの水'
# ---- skills
S0 = SK(bk(FS[0])); fi = lambda T, n: next(j for j, q in enumerate(T.F) if q[0] == n)
HL, CY, LF, PL, NM, KD = (fi(S0, n) for n in ('ヘルプ', '周期', '寿命', '配置地形', '名前', '種類'))
use = {}
for k in S0.rows:
    if k and S0.get(k, HL): use.setdefault(S0.get(k, HL), []).append((k, 'TID_瘴気消滅' in (S0.get(k, PL) or [])))
PLAIN, OVER, NEWL = [], [], {}
for h, l in use.items():
    c = [k for k, x in l if x]
    if not c: continue
    assert all(S0.get(k, KD) in (3, 5) for k, _ in l), h
    if len(c) == len(l): PLAIN.append(h)
    elif all(k.endswith('（バースト）') for k in c): OVER.append(h)
    else: assert all(S0.get(k, KD) == 5 for k, _ in l), h; NEWL[h] = c
assert sum(x for l in use.values() for _, x in l) == 114   # + the row above, which has no text
S = SK(G + 'Skill.bin')
for n in (PERM, W2):
    if n not in S.rows: S.clone(CLR, n)
CYO = S.o(PERM) + S.F[CY][3]; struct.pack_into('<HH', S.K.data, CYO, 0, 1); S.K.ptr.pop(CYO + 8, None); struct.pack_into('<Q', S.K.data, CYO + 8, 0)      # u8[]: entry size 1
S.num(PERM, LF, 0); S.sptr(W2, NM, 'MIID_FW_MiasmaWater'.replace('MIID', 'MSID')); S.sptr(W2, HL, 'MSID_H_FW_MiasmaWater')
for h, c in NEWL.items():
    for k in c: S.sptr(k, HL, h + '_FWMz')
S.save(G + 'Skill.bin')
P = SK(G + 'Person.bin'); assert P.F[13][0].startswith('強制スキル')
for p in ('PID_ソレル', 'PID_オルフェウス'):
    f = P.get(p, 13)
    if PERM not in f: P.strs(p, 13, f[:-1] + [PERM] + f[-1:])
P.save(G + 'Person.bin')
# ---- item and shop
I = SK(G + 'Item.bin'); assert I.i['name'] == 'アイテム'
if IID not in I.rows: I.clone('IID_聖水', IID)
I.sptr(IID, fi(I, '名前'), 'MIID_FW_MiasmaWater'); I.sptr(IID, fi(I, 'ヘルプ'), 'MIID_H_FW_MiasmaWater'); I.sptr(IID, fi(I, '発動エフェクト'), 'Reserve_RodCircle_Start')
if I.get(IID, fi(I, '引数0')): I.strs(IID, fi(I, '引数0'), [])
if I.get(IID, fi(I, '付与スキル')) != [W2]: I.strs(IID, fi(I, '付与スキル'), [W2])
I.save(G + 'Item.bin')
SHOP = '帝都ダグシオン_道具屋'; RS = 112
def shops(K):
    sc = Schema(K); i = [i for i in sc.inst if i['name'] == '店'][0]; fl = sc.types[i['type']]['fields']; out = {}
    for r in range(i['count']):
        h = i['rows'] + 48 * r; n = struct.unpack_from('<H', K.data, h + 0x12)[0]; b = K.target(h + 0x20)[1] if n else None
        out[key(K, h)] = (h, n, b, [[cell(K, b + RS * q, f) for f in fl] for q in range(n)])
    return out, fl
K = IsFile(open(G + 'Item.bin', 'rb').read()); sh, FL = shops(K); h, n, b, rows = sh[SHOP]; assert FL[1][0] == 'アイテム'
if not any(r[1] == IID for r in rows):
    s = next(q for q, r in enumerate(rows) if r[1] == 'IID_毒消し' and r[2] == ['3部'] and r[0] is None and not any(r[3:]))
    nid = max(struct.unpack_from('<H', K.data, v[2] + RS * q + 0x16)[0] for v in sh.values() for q in range(v[1])) + 1
    old = [(bytes(K.data[b + RS * i:b + RS * (i + 1)]), {r: K.ptr[b + RS * i + r] for r in range(0, RS, 8) if (b + RS * i + r) in K.ptr}) for i in range(n)]
    blk = K.append(bytes(RS * (n + 1)))
    for i, (raw, ptrs) in enumerate(old + [old[s]]):
        o = blk + RS * i; K.data[o:o + RS] = raw
        for r, v in ptrs.items(): K.ptr[o + r] = v
    o = blk + RS * n; struct.pack_into('<H', K.data, o + 0x10, n); struct.pack_into('<H', K.data, o + 0x16, nid); K.set_ptr(o + FL[1][3], ('s', IID))
    struct.pack_into('<H', K.data, h + 0x12, n + 1); K.set_ptr(h + 0x20, ('d', blk)); open(G + 'Item.bin', 'wb').write(K.encode())
# ---- texts
def lines(t):      # raw bytes -> [(bytes, shown width)]; tags 0E group tag size params
    out = [[b'', 0]]; p = 0
    while p < len(t):
        c = t[p]
        if c == 0x0E: g, _, z = struct.unpack_from('<HHH', t, p + 1); out[-1][0] += t[p:p + 7 + z]; out[-1][1] += max(0, z // 2 - 2) if g == 4 else 3; p += 7 + z
        elif c == 0x0F: out[-1][0] += t[p:p + 5]; p += 5
        elif c == 0x0A: out.append([b'', 0]); p += 1
        else:
            z = 1 if c < 0x80 else 2 if c < 0xE0 else 3 if c < 0xF0 else 4; out[-1][0] += t[p:p + z]; out[-1][1] += 1; p += z
    return out
def put(t, s, cn):
    L = lines(t); e = s.encode(); lim, soft, sp = ((24, 18, b''), (55, 42, b' '))[not cn]; w = len(s) + len(sp); last = L[-1]; par = cn and last[0].startswith('（'.encode())
    if not par and last[1] + w <= soft: last[0] += sp + e
    elif len(L) < 3: L.insert(len(L) - par, [e, len(s)])
    elif not cn:
        if last[1] + w > lim: return None
        last[0] += sp + e
    else:
        ok = [x for x in L if x[0].endswith('。'.encode()) and '：'.encode() not in x[0] and x[1] + w <= lim]
        j = [i for i in range(len(L) - 1 - par) if L[i][1] + L[i + 1][1] <= lim and '：'.encode() not in L[i][0] + L[i + 1][0]]
        if ok: ok[-1][0] += e
        elif j: i = j[0]; L[i:i + 2] = [[L[i][0] + L[i + 1][0], 0]]; L.insert(len(L) - par, [e, len(s)])
        else: return None
    r = b'\n'.join(x[0] for x in L); q = lines(r); assert len(q) <= 3 and max(x[1] for x in q) <= lim, (r, q); return r
A1, A2, A3 = ('Clears miasma.', '驱散瘴气。'), ('In Overblaze, clears miasma.', '圣焰爆发时，驱散瘴气。'), ('After unit acts, clears miasma within 2 spaces.', '行动后，驱散2格内的瘴气。')
JOB = [(h, h, A1) for h in PLAIN] + [(h, h, A2) for h in OVER] + [(h, h + '_FWMz', A1) for h in NEWL] + [(h, h, A3) for h in ('MSID_H_PowerAwakening+', 'MSID_H_StormAwakening+', 'MSID_H_FW_Disp_Solel', 'MSID_H_FW_Disp_Orpheus')]
ADD = {'Skill': {'MSID_FW_MiasmaWater': ('Purifying Water', '净化之水', 'MSID_HolyWater'), 'MSID_H_FW_MiasmaWater': (A3[0], A3[1], 'MSID_H_R_HolyWater')},
       'Item': {'MIID_FW_MiasmaWater': ('Purifying Water', '净化之水', 'MIID_HolyWater'), 'MIID_H_FW_MiasmaWater': ('Clears miasma within 2 spaces of unit.', '驱散自身周围2格内的瘴气。', 'MIID_H_HolyWater')}}
for n, lang in enumerate(('USen', 'CNzh')):
    for t in ('Skill', 'Item'):
        f = 'Msg/%s/%s.msbt.zst' % (lang, t); m, _ = msbtx.load(R + f); o, _ = msbtx.load(bk(f)); want = {l: (v[n].encode() + b'\0', v[2]) for l, v in ADD[t].items()}
        for src, dst, s in JOB if t == 'Skill' else []:
            raw = o.texts[o.labels[src]]; assert raw.endswith(b'\0'); r = put(raw[:-1], s[n], n)
            if r is None: print(lang, 'no room', src)
            if '-v' in sys.argv and r: print(lang, dst, re.sub(rb'\x0e.{6}', b'#', r, flags=re.S).decode(errors='replace').replace('\n', ' / '))
            want[dst] = ((r or raw[:-1]) + b'\0', src)
        for l, (v, like) in want.items():
            if l in m.labels: m.texts[m.labels[l]] = v
            else: m.add(l, v, like)
        e = m.encode()
        if msbtx.raw(R + f) != e: open(R + f, 'wb').write(zstandard.ZstdCompressor(level=19).compress(e))
        m, _ = msbtx.load(R + f); ch = {l for l in o.labels if m.texts[m.labels[l]] != o.texts[o.labels[l]]}; new = set(m.labels) - set(o.labels); assert ch | new <= set(want), (ch | new) - set(want)
        print(lang, t, 'changed', len(ch), 'new', len(new))
for c in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + c[0]] + c[1:], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]; print(r.stdout.strip()[-200:])
# ---- diff against the backups
for f in FS[:3]:
    X, Y = SK(bk(f)), SK(R + f); D = [(k, Y.F[j][0], Y.get(k, j)) for k in X.rows if k for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)]
    print(f, 'new', [(k, [(Y.F[j][0], Y.get(k, j)) for j in range(len(Y.F)) if Y.get(k, j) not in (0, None, [], '')]) for k in Y.rows if k not in X.rows], '| changed cells', len(D), {d[1] for d in D}, D[:3])
X, Y = (shops(IsFile(open(p, 'rb').read()))[0] for p in (bk(FS[2]), G + 'Item.bin')); assert list(X) == list(Y) and all(X[s][3] == Y[s][3][:len(X[s][3])] for s in X); print([(s, Y[s][3][len(X[s][3]):]) for s in X if X[s][3] != Y[s][3]])
