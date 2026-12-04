"""Perch (bird) lines for 23 army units that had none or only greetings.
- Msg/<USen|CNzh>/Bird.msbt.zst (new in the mod, built from the game's file): text from bird_data.py.
  Labels MID_SV_Bird_<code>_m01_01/02, _m02_01..10, _m03_01, _m04_01. New entries copy the attribute record of an
  entry with no speaker strings (Cle_m01_01), or of the unit's own m01_01 where the game already has one.
- GameData/Facility.bin (new in the mod): 14 rows added to 止まり木質問 (person + ten liked replies); for the nine
  units that already have a row, the written lines follow the game's row."""
import sys, struct, os, re, zstandard, json
for p in ('/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/p1rec'): sys.path.insert(0, p)
import msbtx, bird_data as B
from isfile import IsFile
from isschema import Schema
from dump import cell
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
VAN = '/home/claude/gd/x/GameData/Facility.bin'
def wrap_en(t, lim=56):
    if len(t) <= lim: return t
    sp = [i for i, c in enumerate(t) if c == ' ']
    best = min(sp, key=lambda i: abs(i - len(t) / 2))
    a, b = t[:best], t[best + 1:]; assert len(a) <= 59 and len(b) <= 59, t
    return a + '\n' + b
def wrap_cn(t, lim=20):
    if len(t) <= lim: return t
    cut = [i + 1 for i, c in enumerate(t[:-1]) if c in '，。？！、…”' and t[i + 1] not in '，。？！、…”']
    cut = [i for i in cut if i <= 24 and len(t) - i <= 24]
    i = min(cut, key=lambda i: abs(i - len(t) / 2)) if cut else (len(t) + 1) // 2
    a, b = t[:i], t[i:]; assert len(a) <= 24 and len(b) <= 24, t
    return a + '\n' + b
# ---- Facility.bin
K = IsFile(open(VAN, 'rb').read()); S = Schema(K)
def inst(): return [i for i in S.inst if i['name'] == '止まり木質問'][0]
i = inst(); t = S.types[i['type']]; F = t['fields']; rs = t['rs']; FO = {f[0]: f[3] for f in F}
ANS = {K.pstr(K.ptr[o + 8][1])[5:] for o in [[x for x in S.inst if x['name'] == '止まり木回答'][0]['rows'] + 40 * r for r in range(23)]}
assert set(B.A.values()) == ANS, set(B.A.values()) ^ ANS
have = {}
for r in range(i['count']):
    o = i['rows'] + rs * r; row = [str(cell(K, o, f)) for f in F]
    have.setdefault(row[0], []).append(row)
added = []
for name, u in B.U.items():
    ans = [B.A[q[0]] for q in u['q']]; assert len(ans) == 10
    if u['pid'] in have:
        assert have[u['pid']][0][2:] == ans, (name, have[u['pid']][0][2:], ans); continue
    i = inst(); end = i['rows'] + rs * i['count']
    tmpl = [i['rows'] + rs * r for r in range(i['count']) if K.pstr(K.ptr[i['rows'] + rs * r + 8][1]) == 'PCHQ_クレオブロス'][0]
    gmax = max(struct.unpack_from('<H', K.data, i['rows'] + rs * r + 0x16)[0] for r in range(i['count']))
    K.insert(end, rs); K.data[end:end + rs] = K.data[tmpl:tmpl + rs]
    for sl, v in list(K.ptr.items()):
        if tmpl <= sl < tmpl + rs: K.ptr[end + sl - tmpl] = v; K.slot_order.append(end + sl - tmpl)
    lab = 'PCHQ_' + u['pid'][4:]
    K.set_ptr(end + 8, ('s', lab)); K.labels.append([end, lab]); K.labels.sort(key=lambda l: l[0])
    K.set_ptr(end + FO['個人'], ('s', u['pid']))
    for n, a in enumerate(ans): K.set_ptr(end + FO['正答%d' % (n + 1)], ('s', a))
    at = i['at'] + (rs if i['at'] >= end else 0)
    struct.pack_into('<H', K.data, at + 0x12, i['count'] + 1)
    struct.pack_into('<H', K.data, end + 0x10, i['count']); struct.pack_into('<H', K.data, end + 0x16, gmax + 1)
    K = IsFile(K.encode()); S = Schema(K); added.append(name)
open(G + 'GameData/Facility.bin', 'wb').write(K.encode())
# verify
K2 = IsFile(open(G + 'GameData/Facility.bin', 'rb').read()); S2 = Schema(K2); K0 = IsFile(open(VAN, 'rb').read()); S0 = Schema(K0)
# outside the added rows the file must equal the game's: same pointers (moved with the rows), same bytes but the row count
i0 = [x for x in S0.inst if x['name'] == '止まり木質問'][0]; END = i0['rows'] + rs * i0['count']; ADD = rs * len(added)
mv = lambda x: x + ADD if x >= END else x
p0 = {mv(a): (k, (mv(v) if k == 'd' else K0.pstr(v))) for a, (k, v) in K0.ptr.items()}
p2 = {a: (k, (v if k == 'd' else K2.pstr(v))) for a, (k, v) in K2.ptr.items() if not (END <= a < END + ADD)}
assert p0 == p2
d0 = bytes(K0.data); d2 = bytes(K2.data[:END]) + bytes(K2.data[END + ADD:]); assert len(d0) == len(d2)
slots = {a + k for a in K0.ptr for k in range(8)}
diff = [x for x in range(len(d0)) if d0[x] != d2[x] and x not in slots]
assert diff == [i0['at'] + 0x12] and d0[diff[0]] == i0['count'] and d2[diff[0]] == i0['count'] + len(added), diff
assert [(x['name'], x['count']) for x in S2.inst] == [(x['name'], x['count'] + (len(added) if x['name'] == '止まり木質問' else 0)) for x in S0.inst]
i2 = [x for x in S2.inst if x['name'] == '止まり木質問'][0]
got = {}
for r in range(i2['count']):
    o = i2['rows'] + rs * r; row = [str(cell(K2, o, f)) for f in F]; got.setdefault(row[0], []).append((K2.pstr(K2.ptr[o + 8][1]), row))
for name, u in B.U.items():
    lab, row = got[u['pid']][0]; assert row[2:] == [B.A[q[0]] for q in u['q']] and row[1] == '[]', name
print('Facility.bin: rows added', len(added), added, 'total', i2['count'])
# ---- text
C = zstandard.ZstdCompressor(level=19)
for lang, col, wrap in (('USen', 0, wrap_en), ('CNzh', 1, wrap_cn)):
    M, _ = msbtx.load('/home/claude/msg_in/usen/%s/Bird.msbt.zst' % lang); n0 = len(M.labels); new = chg = 0
    def put(lab, txt, like):
        global new, chg
        bb = (wrap(txt) + '\x00').encode()
        if lab in M.labels:
            assert M.texts[M.labels[lab]].split(b'\0')[0] == b'', lab     # never overwrite a line the game has
            M.texts[M.labels[lab]] = bb; chg += 1
        else: M.add(lab, bb, like); new += 1
    # part-voice number of each new line (attribute byte 53: the numbered clip V_PTV_<voice>_NN the text system plays
    # when a line has no voice of its own). Picked the way the game's own bird lines pair numbers with liked replies.
    # Units the game gave no bird lines are assumed to have the short clip set (1-18); the seven Part 3 units use 1-40.
    SMALL = dict(Nod=(18, 17), Spread=(16, 17), Tilt=(18, 17), Gaze=(17, 11), SingBeautiful=(16, 18), Intimidate=(18, 12), SingSoft=(14, 17),
                 Flap=(16, 17), Somersault=(11, 18), Still=(15, 17), Preen=(18,), Closer=(18,), Cling=(16,), SingVigor=(16,), NodTimid=(11,))
    FULL = dict(Nod=(36, 32, 18), Spread=(36, 16, 33), Tilt=(31, 36, 18), Gaze=(35, 33, 19), SingBeautiful=(23, 34), Intimidate=(31, 34),
                SingSoft=(26, 23), Flap=(35, 30), Somersault=(18, 11), Still=(34, 15), Preen=(18,), Flutter=(33,))
    def ptv(u, n, ans):
        tab = FULL if u['g1'] is None else SMALL
        opts = tab.get(ans, (36,) if u['g1'] is None else (17,)); return opts[n % len(opts)]
    def setptv(lab, num):
        r = M.atr_recs[M.labels[lab]]; assert len(r) == 74; r[53] = num
    for name, u in B.U.items():
        c = u['code']; own = 'MID_SV_Bird_%s_m01_01' % c
        like = own if (own in M.labels and u['g1'] is None) else 'MID_SV_Bird_Cle_m01_01'
        for key, suf in (('g1', 'm01_01'), ('g2', 'm01_02'), ('b1', 'm03_01'), ('b2', 'm04_01')):
            lab = 'MID_SV_Bird_%s_%s' % (c, suf)
            if u[key] is None: assert lab in M.labels and M.texts[M.labels[lab]].split(b'\0')[0], lab
            else: put(lab, u[key][col], like)
        for n, q in enumerate(u['q']): put('MID_SV_Bird_%s_m02_%02d' % (c, n + 1), q[1 + col], like)
        for n, q in enumerate(u['q']): setptv('MID_SV_Bird_%s_m02_%02d' % (c, n + 1), ptv(u, n, q[0]))
        if u['g1'] is not None:
            for suf, num in (('m01_01', 7), ('m01_02', 8), ('m03_01', 2), ('m04_01', 8)): setptv('MID_SV_Bird_%s_%s' % (c, suf), num)
    # speaker + facial expression (attribute fields 3 and 6), which the game's own bird lines carry; lines built from the
    # attribute-less template (Cle) had neither, so the unit only moved its mouth
    EXPR_SLOT = {'m01_01': 'ニコ', 'm01_02': '期待', 'm03_01': '期待', 'm04_01': 'ニコ'}
    EXPR_Q = ['期待', 'ニコ', '同意', '喜び同意', '企み', '期待', 'ニコ', '歓喜', '同意', '喜び同意']
    EXPR_Q_OWN = {'Gan': ['通常', '同意', '期待', '通常', '同意', '期待', '通常', '深刻', '落ち込み', 'ニコ'], 'Mar': ['同意', '期待', '企み', '同意', '期待', '同意', '企み', '期待', '同意', '喜び同意'],
                  'Mna': ['企み', '期待', '呆れ2', '企み', '喜び同意', '期待', '企み', '呆れ2', '期待', '喜び同意'], 'Lon': ['同意', '期待', '同意', '呆れ2', '期待', '同意', '深刻', '期待', '同意', '呆れ2'],
                  'Ish': ['期待', '企み', 'ニコ', '歓喜', '企み', '落ち込み', '歓喜', '企み', '呆れ2', '期待']}
    def fget_(i, n):
        o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; tt = bytes(M.atr_tail); return tt[o:tt.find(b'\0', o)].decode('utf8', 'replace')
    def fset_(i, n, val):
        off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
    nexp = 0
    for name, u in B.U.items():
        c = u['code']; spk = u['pid'][4:]
        labs = [('MID_SV_Bird_%s_%s' % (c, s), e) for s, e in EXPR_SLOT.items()] + [('MID_SV_Bird_%s_m02_%02d' % (c, n + 1), EXPR_Q_OWN.get(c, EXPR_Q)[n]) for n in range(10)]
        for lab, e in labs:
            i = M.labels[lab]
            if fget_(i, 3) or fget_(i, 6): continue
            fset_(i, 3, spk); fset_(i, 6, e); nexp += 1
    print(lang, 'speaker + expression set on', nexp, 'lines')
    # attribute byte 69 / AOCM: 1 / 255 on every real game line, 2 / 254 only on the game's blank placeholders (Cle / Mys)
    # that the new lines were copied from (bird_attr_fix.py, owner 2026-12-04: added units only moved their lips)
    for l_, i_ in M.labels.items():
        if l_.startswith('MID_SV_Bird_') and M.texts[i_].split(b'\0')[0] and M.atr_recs[i_][69] == 2 and M.aocm[i_] == 254:
            M.atr_recs[i_][69] = 1; M.aocm[i_] = 255
    out = G + 'Msg/%s/Bird.msbt.zst' % lang; open(out, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(out); V, _ = msbtx.load('/home/claude/msg_in/usen/%s/Bird.msbt.zst' % lang)
    same = sum(1 for l, i in V.labels.items() if M2.texts[M2.labels[l]] == V.texts[i])
    for name, u in B.U.items():
        for n in range(1, 11): assert M2.texts[M2.labels['MID_SV_Bird_%s_m02_%02d' % (u['code'], n)]].split(b'\0')[0], (name, n)
        for suf in ('m01_01', 'm01_02', 'm03_01', 'm04_01'): assert M2.texts[M2.labels['MID_SV_Bird_%s_%s' % (u['code'], suf)]].split(b'\0')[0], (name, suf)
    ml = max(len(x) for l, i in M2.labels.items() if l not in V.labels or V.texts[V.labels[l]] != M2.texts[i] for x in M2.texts[i].split(b'\0')[0].decode().split('\n'))
    print(lang, 'labels', n0, '->', len(M2.labels), 'new', new, 'filled', chg, 'game lines unchanged', same, 'of', len(V.labels), 'longest new line', ml)
