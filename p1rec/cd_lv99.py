"""Owner 2026-12-05: user save 000 (2).zip, every file with clear data:
 1. add Solel, Lyrah and Gladius to the clear roster: Lv 99, support 3200 (the value of every maxed pair) with everyone,
    masteries as the other records (2560 each, all 13), tailored weapons / accessories / equipped arts and skills.
 2. every clear-roster record to Lv 99 with stats recalculated like "Every unit reset to Lv 50" (CHANGES 2026-11-23):
    gains = sum over level-ups 1->99 of (personal growth + current class growth bonus (Job 67-75) + growth bonus of the
    carried mount at bond 5 (Job 乗り物 71-79) + skill growth bonuses (Skill 108-116, level conditions 引数1 1015)) / 100,
    remainder -> progress byte; exp 9800 ((Lv-1) x 100, as 4900 at Lv 50 / 7000 at Lv 71); current HP = new max HP.
    This model reproduces 85 of the 86 Lv 50/71 records of the input exactly (stats and progress); not Gilchris (Lv 71).
New records: copied from a same-class clear record (Aurora -> Solel, Jura -> Lyrah, Guzran -> Gladius), as c5_save.py
does from Maria: person id, unique id, battalion/mount removed, clean(); learned list = template's minus the template's
own (non-generic) LID entries, plus the new unit's LID; arts known = equipped arts. Item extras are copied from another
roster record holding the same item (they start with the item's row index); none -> empty, as c5_save.py.
usage: cd_lv99.py <in dir> <out dir>   (never writes the input); then, for files that still had 87-unit support tables:
       sl_save.py <out files> ; cd_lv99.py --supports <out files>"""
import sys, os, struct, collections
for q in ('/home/claude/work160', '/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/repo/fefw-editor'):
    sys.path.insert(0, q)
import fefw_core as core
from sk import SK
from isfile import IsFile
from isschema import Schema
from dump import cell, key
H = core.id_hash
_src = open('/home/claude/p1rec/fix_supports3.py').read(); _ns = {}
exec(_src[_src.index('def splice_nocheck'):_src.index('def run(fn)')], {'struct': struct, 'core': core}, _ns)
_orig = core.SaveTree.splice; NOCHECK = []
def _splice(self, owner, at, length, insert):
    try: return _orig(self, owner, at, length, insert)
    except core.SaveError: NOCHECK.append(at); return _ns['splice_nocheck'](self, owner, at, length, insert)
core.SaveTree.splice = _splice
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
P = SK(G + 'Person.bin'); J = SK(G + 'Job.bin'); S = SK(G + 'Skill.bin'); I = SK(G + 'Item.bin')
PH = {H(k): k for k in P.rows if k}; JH = {H(k): k for k in J.rows if k}; SH = {H(k): k for k in S.rows if k}
_K = IsFile(open(G + 'Job.bin', 'rb').read()); _S = Schema(_K)
_mi = [i for i in _S.inst if i['name'] == '乗り物'][0]; _mt = _S.types[_mi['type']]
MOUNT = {}
for r in range(_mi['count']):
    o = _mi['rows'] + _mt['rs'] * r; k = key(_K, o)
    if k: MOUNT[k] = [cell(_K, o, f) for f in _mt['fields']]
MH = {H(k): k for k in MOUNT}
_Kg = IsFile(open(G + 'Growth.bin', 'rb').read()); _lab = {n: l for l, n in _Kg.labels}
def lid(Lb):
    h = _lab[Lb]; c = struct.unpack_from('<H', _Kg.data, h + 0x12)[0]; b = _Kg.target(h + 0x20)[1]
    return [_Kg.pstr(_Kg.ptr[b + 72 * q + 40][1]) for q in range(c)]
GEN = set(lid('LID_汎用'))
LV = 99
def pgrow(pid): return [P.get(pid, j) for j in range(87, 96)]
def jgrow(jid): return [J.get(jid, j) for j in range(67, 76)]
def mgrow(mid): return MOUNT[mid][115:124]                     # bond level 5 growth block
def expand(sids):
    out = []; st = list(sids)
    while st:
        s = st.pop()
        if s in out or s not in S.rows: continue
        out.append(s); st += [x for x in (S.get(s, 119) or []) if isinstance(x, str)]
    return out
OPS = {4: lambda a, b: a >= b, 5: lambda a, b: a < b}
def skill_growth(ex, lv):
    g = [0] * 9
    for s in ex:
        v = [S.get(s, j) or 0 for j in range(108, 117)]
        if not any(v): continue
        ok = True
        for a, c, b in ((23, 24, 25), (27, 28, 29)):
            A = S.get(s, a) or 0
            if A == 0: continue
            assert A == 1015 and S.get(s, c) in OPS, (s, A, S.get(s, c))
            ok = ok and OPS[S.get(s, c)](lv, S.get(s, b))
        if ok: g = [x + y for x, y in zip(g, v)]
    return g
def sim(pid, jid, mid, sids, lv_to):
    base = [a + b + c for a, b, c in zip(pgrow(pid), jgrow(jid), mgrow(mid) if mid else [0] * 9)]
    ex = expand(sids); tot = [0] * 9
    for L in range(1, lv_to):
        tot = [t + b + s for t, b, s in zip(tot, base, skill_growth(ex, L))]
    return [t // 100 for t in tot], [t % 100 for t in tot]
def unit_sids(pid, jid, lists):
    return list(P.get(pid, 13) or []) + list(J.get(jid, 14) or []) + [SH.get(x, '') for x in lists[5]] + [SH.get(x, '') for x in lists[1]]
def route_lists(p):
    f = core.SaveFile(p); T = core.SaveTree.read(p); N = T.nodes; ud = f.block('GameUserData')
    for i, n in enumerate(N):
        if not (ud.start <= n.start < n.end <= ud.end): continue
        ks = [j for j in range(len(N)) if N[j].parent == i]
        if len(ks) == 9 and sum(1 for j in ks if N[j].end - N[j].start == 160) >= 6:
            return f, T, i, ks, [[core.SaveUnit.read(f, s) for s in T._u_starts if N[j].start <= s < N[j].end] for j in ks]
def squad_at(q, st, end):
    for j in range(end - 11, st, -1):
        if q[j] == 4 and q[j + 1] == 0 and q[j + 2] == 5 and q[j + 3] <= 16:
            s = j + 4 + 8 * q[j + 3]
            if 7 <= end - s <= 10 and not any(q[s + 7:end]): return s
    return None
def clean(q, v):
    t = core.tail_at(q, v.start, v.end); q[t - 9] = 0
    s = squad_at(q, v.start, v.end)
    if s is not None: q[s:s + 7] = b'\x00\x00\x00\x00\x00\xff\xff'
NEW = [
 dict(pid='PID_ソレル', tpl='PID_アウロラ', job='JID_ザ・トライデント',
      weapons=['IID_ソレルの輝槍＋５', 'IID_スレンドスピア＋３', 'IID_白羽のお守り＋３', 'IID_調合薬'],
      arts=['SID_聖突槍', 'SID_光輝の一撃', 'SID_風切りの氷槍', 'SID_流風槍', 'SID_魔法指揮＋＋'],
      abil=['SID_FW_預兆＋', 'SID_槍術の深奥', 'SID_白魔術の深奥', 'SID_魔防の大防御', 'SID_咄嗟の回避＋']),
 dict(pid='PID_FW_ライラー', tpl='PID_ジュラ', job='JID_ジ・アヴァタール',
      weapons=['IID_銀の剣＋３', 'IID_魔導の杖', 'IID_黒翼のお守り＋３', 'IID_調合薬'],
      arts=['SID_マジックブロー', 'SID_マジックコンボ', 'SID_魔刃', 'SID_魔法指揮＋＋'],
      abil=['SID_FW_傀儡糸＋', 'SID_黒魔術の深奥', 'SID_抵抗魔装＋', 'SID_魔防の大防御', 'SID_窮地の回避術']),
 dict(pid='PID_グラディウス', tpl='PID_グザラン', job='JID_ソードマスター',
      weapons=['IID_グラディウスの大剣＋３', 'IID_キルソード＋３', 'IID_狩人の指輪', 'IID_必聖の宝珠', 'IID_調合薬'],
      arts=['SID_空割り', 'SID_大剛撃', 'SID_双刃', 'SID_風薙ぎ', 'SID_流星'],
      abil=['SID_FW_拳語＋', 'SID_剣術の深奥', 'SID_技の冴え', 'SID_白兵の間合い＋', 'SID_咄嗟の回避＋'])]
def own_lid(pid): return [s for Lb in P.get(pid, 12) if Lb != 'LID_汎用' for s in lid(Lb)]
for c in NEW:
    c['lid'] = own_lid(c['pid'])
    for x in c['weapons']: assert x in I.rows, x
    for x in c['arts'] + c['abil']: assert x in S.rows, x
    for x in c['arts']: assert S.get(x, 8) == 2, x
    for x in c['abil']: assert S.get(x, 8) == 1, x
    c['spells'] = [S.get(x, 124) for x in c['lid'] if S.get(x, 8) == 0 and isinstance(S.get(x, 124), str) and I.get(S.get(x, 124), 4) in (5, 6)]
# support tables (sl_save.py)
_R = SK(G + 'Reliance.bin'); RID = [key(_R.K, _R.i['rows'] + _R.t['rs'] * r) for r in range(_R.i['count'])]
def fnv(b):
    h = 0x811c9dc5
    for c_ in b: h = (h * 0x01000193) & 0xffffffff; h ^= c_
    return h
NR = len(RID); PAIRS = [(RID[i], RID[j]) for i in range(NR) for j in range(i + 1, NR)]; HS = [fnv(f'{a}_{b}'.encode()) for a, b in PAIRS]
MINE = {'RID_ソレル', 'RID_ライラー', 'RID_グラディウス'}; assert MINE <= set(RID)
def copies(p, cnt, ref):
    out = []; i = p.find(struct.pack('<H', cnt))
    while i != -1:
        if i + 2 + 12 * cnt <= len(p) and all(struct.unpack_from('<I', p, i + 2 + 12 * k)[0] == ref[k] for k in range(cnt)): out.append(i)
        i = p.find(struct.pack('<H', cnt), i + 1)
    return out

def items_or_err(f, u):
    try: return [(x.id, x.extra, x.magic) for x in core.unit_items(f, u)]
    except core.SaveError as e: return ('unreadable', u.items)
def snapshot(p):
    f = core.SaveFile(p); out = []
    for u in f.units():
        g = core.gear(f, u)
        out.append(((u.person, bytes(p[u.start + 18:u.start + 26])), u.klass, u.masteries, u.classes, items_or_err(f, u),
            u.skill_lists, g and (g.ride, g.legion), bytes(p[u.start + 26:u.start + 67])))
    return out

def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception as e: return 'not a save: %s' % e
    r = route_lists(p)
    if r is None: return 'no clear data node'
    f, T, i, ks, L = r; slot = max(range(9), key=lambda j: len(L[j]))
    if not L[slot]: return 'clear data empty - not changed'
    before = snapshot(p); log = []; newids = set()
    # 1. new records
    extra = {}
    for u in L[slot]:
        for it in core.unit_items(f, u):
            if it.extra: extra.setdefault(it.id, it.extra)
    for c in NEW:
        PID = H(c['pid']); f, T, i, ks, L = route_lists(p)
        if PID in {v.person for v in L[slot]}: log.append((c['pid'], 'already in clear data')); continue
        tpl = next(v for v in L[slot] if v.person == H(c['tpl'])); assert tpl.klass == H(c['job'])
        sT = core.SaveTree.read(p); node = sT.node_at(tpl.start); ro = L[slot]; at = ro[-1].end; cnt_at = T.nodes[ks[slot]].start + 5
        assert p[cnt_at] == len(ro), (p[cnt_at], len(ro))
        p = bytearray(T.splice(ks[slot], at, 0, sT.copy_object(node, at))); p[cnt_at] = len(ro) + 1
        def me():
            f, T, i, ks, L = route_lists(p); return core.SaveFile(p), next(x for x in L[slot] if x.person in (PID, H(c['tpl'])) and x.start >= at)
        f2, v = me(); assert v.start == at
        struct.pack_into('<I', p, v.start + 10, PID)
        used = {bytes(p[x.start + 18:x.start + 26]) for x in core.SaveFile(p).units()} | {bytes(p[x.start + 18:x.start + 26]) for x in route_lists(p)[4][slot] if x.start != v.start}
        base = struct.unpack('<Q', bytes(p[v.start + 18:v.start + 26]))[0]; k = 1
        rid = struct.pack('<Q', (base + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF)
        while rid in used: k += 1; rid = struct.pack('<Q', (base + 0x9E3779B1 * k) & 0xFFFFFFFFFFFFFFFF)
        p[v.start + 18:v.start + 26] = rid; newids.add((PID, rid))
        f2, v = me(); g = core.gear(f2, v)
        if g and (g.legion or g.ride): p = bytearray(core.with_gear(f2, v, g, None, None))
        f2, v = me(); clean(p, v)
        f2, v = me(); lists = [list(l) for l in v.skill_lists]
        drop = {H(x) for x in own_lid(c['tpl']) if x not in GEN and x not in c['lid']} | {x for x in lists[5] if S.get(SH.get(x, ''), 8) == 10}
        learned = [x for x in lists[5] if x not in drop] + [H(x) for x in c['lid']]
        seen = set(); learned = [x for x in learned if not (x in seen or seen.add(x))]
        for x in c['arts'] + c['abil']: assert H(x) in learned, (c['pid'], x)
        arts = [H(x) for x in c['arts']]; abil = [H(x) for x in c['abil']]
        for idx, new in ((6, learned), (1, arts), (4, arts), (2, abil)):
            f2, v = me(); p = bytearray(core.with_skill_list(f2, v, idx, new))
        f2, v = me()
        items = [core.Item(H(w), extra.get(H(w), b'')) for w in c['weapons']] + [core.Item(H(s), extra.get(H(s), b''), True) for s in c['spells']]
        p = bytearray(core.with_items(f2, v, items))
        log.append((c['pid'], 'added from', c['tpl'], 'learned', len(learned), 'items', len(items)))
    # 2. every clear record to Lv 99
    f, T, i, ks, L = route_lists(p); rows = []
    for u in L[slot]:
        pid = PH[u.person]; jid = JH[u.klass]; g = core.gear(f, u)
        mid = MH[g.ride.id & 0xffffffff] if g and g.ride else None
        gains, prog = sim(pid, jid, mid, unit_sids(pid, jid, u.skill_lists), LV)
        for s in range(9):
            b = P.get(pid, 41 + s) + J.get(jid, 23 + s); cap = min(P.get(pid, 98 + s), J.get(jid, 45 + s))
            if b + gains[s] > cap: gains[s] = cap - b; prog[s] = 0
        old = (p[u.start + 59], list(u.stats))
        for s in range(9): struct.pack_into('<h', p, u.start + 37 + 2 * s, gains[s]); p[u.start + 26 + s] = prog[s]
        p[u.start + 59] = LV; struct.pack_into('<H', p, u.start + 60, (LV - 1) * 100)
        hp = P.get(pid, 41) + J.get(jid, 23) + gains[0]; struct.pack_into('<h', p, u.start + 64, hp)
        rows.append((pid, jid, mid, old, [P.get(pid, 41 + s) + J.get(jid, 23 + s) + gains[s] for s in range(9)]))
    # 3. supports
    tabs = copies(p, len(HS), HS); nset = 0
    for at in tabs:
        for k, (a, b) in enumerate(PAIRS):
            if a in MINE or b in MINE:
                o = at + 2 + 12 * k + 4
                if struct.unpack_from('<I', p, o)[0] != 3200: struct.pack_into('<I', p, o, 3200); nset += 1
    # checks
    core.SaveTree.read(p); after = snapshot(p)
    after = [x for x in after if x[0] not in newids]; assert len(after) == len(before), (len(after), len(before))
    for v0, v1 in zip(before, after):
        assert v0[:7] == v1[:7], (PH.get(v0[0][0]), 'record changed outside stats')
    f, T, i, ks, L = route_lists(p)
    assert all(p[u.start + 59] == LV for u in L[slot]) and {H(c['pid']) for c in NEW} <= {u.person for u in L[slot]}
    for at in copies(p, len(HS), HS):
        for k, (a, b) in enumerate(PAIRS):
            if a in MINE or b in MINE: assert struct.unpack_from('<I', p, at + 2 + 12 * k + 4)[0] == 3200
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(core.pack(raw, p))
    chk = bytearray(core.unpack(open(dst, 'rb').read())); assert chk == p
    return dict(log=log, roster=len(L[slot]), tables=len(tabs), support_cells=nset, nocheck=len(NOCHECK), rows=rows)

def supports_pass(path):
    """After sl_save.py has made the 89-unit tables: every pair with Solel / Lyrah / Gladius -> 3200, in every copy."""
    raw = open(path, 'rb').read(); p = bytearray(core.unpack(raw)); tabs = copies(p, len(HS), HS); n = 0
    for at in tabs:
        for k, (a, b) in enumerate(PAIRS):
            if a in MINE or b in MINE:
                o = at + 2 + 12 * k + 4
                if struct.unpack_from('<I', p, o)[0] != 3200: struct.pack_into('<I', p, o, 3200); n += 1
    core.SaveTree.read(p); core.SaveFile(p).units()
    if n: open(path, 'wb').write(core.pack(raw, p))
    return len(tabs), n

if __name__ == '__main__' and sys.argv[1] == '--supports':
    for path in sys.argv[2:]: print(os.path.basename(path), 'tables, cells set', supports_pass(path), flush=True)
elif __name__ == '__main__':
    import json, shutil
    ind, outd = sys.argv[1], sys.argv[2]; rep = {}
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn)
        if not os.path.isfile(src): continue
        NOCHECK.clear(); res = run(src, os.path.join(outd, fn)); rep[fn] = res
        if isinstance(res, str): os.makedirs(outd, exist_ok=True); shutil.copy2(src, os.path.join(outd, fn))
        print(fn, res if isinstance(res, str) else {k: v for k, v in res.items() if k != 'rows'}, flush=True)
    json.dump(rep, open(os.path.join(outd, '..', 'cd_lv99_report.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
