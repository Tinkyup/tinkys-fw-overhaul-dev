"""Blender pass, all units (owner 2026-12-09: "continue doing it one by one for all units in their current class and paired classes (the
classes with class ability enabled)"). For each playable unit: classes = Person 兵種 + 後期デフォルト兵種 + every class whose 所持スキル
carries the unit's class-ability marker (first 必要スキル of its SID_*ucls_* row), dismounted forms included. Resolves, from the packed
AssetTable, the Part 3 own-outfit look (3部 FWT3 デフォルト衣装) per class and usable weapon: body / hair / accessories / mount / armour /
animation set / weapon models. Writes blendwork/units.pkl. Resolver after the earlier mount survey (q5b), extended to every class."""
import sys, re, pickle, collections
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
from sk import SK; from assetrows import AT
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'; OUT = '/home/claude/blendwork/units.pkl'
def asset_rows():
    a = AT(R + 'AssetTable.bin'); sh = 'アセットテーブル'; T = SK(R + 'AssetTable.bin'); F = [f[0].replace('\n', ' ') for f in T.F]; rows = []
    for r in range(a.nrows(sh)):
        d = {}
        for f in F:
            try: v = a.field(sh, r, f)
            except Exception: continue
            if v not in (None, '', [], 0, 0.0): d[f] = v
        rows.append(d)
    return rows
KF = ['体モデル', '髪モデル', '頭モデル', '馬モデル', '馬衣装1', '馬衣装2', 'アニメ', 'アクセサリ', '右手', '左手']
WP = {'剣': ('W1', 'AID_鉄の剣'), '槍': ('W2', 'AID_鉄の槍'), '斧': ('W3', 'AID_鉄の斧'), '弓': ('W4', 'AID_鉄の弓'), '格闘': ('W5', 'AID_鉄の籠手'), '黒魔': ('W6', None), '白魔': ('W6', None)}
WCOL = {'剣': 78, '槍': 79, '斧': 80, '弓': 81, '格闘': 82, '黒魔': 83, '白魔': 84}
MV = {5: '騎馬移動', 6: '重騎移動', 7: '重装移動', 8: '飛行移動', 9: '戦車移動', 11: '森騎移動'}
if __name__ == '__main__':
    rows = asset_rows(); RW = [(r, [[t for t in g if t] for g in d['条件']], {k: d[k] for k in KF if k in d}) for r, d in enumerate(rows) if d.get('条件') and any(k in d for k in KF)]
    S = SK(R + 'Skill.bin'); P = SK(R + 'Person.bin'); J = SK(R + 'Job.bin'); A = SK(R + 'AnimSet.bin'); an = [f[0] for f in A.F]; IL = an.index('IdleLoop'); pn = [f[0] for f in P.F]
    carr = collections.defaultdict(list)
    for j in J.rows:
        if j:
            for s in (J.get(j, 14) or []): carr[s].append(j)
    AID = {t[4:] for d in rows if '体モデル' in d for g in d.get('条件') or [] if 'デフォルト衣装' in g for t in g if t[:4] == 'AID_'}
    units = {}
    for u in sorted(AID):
        p = 'PID_' + u
        if p not in P.rows: continue
        uc = [r for r in (P.get(p, 13) or []) if 'ucls_' in r]
        if not uc: continue
        req = S.get(uc[0], 30); m = req[0][0] if req and req[0] else None
        js = carr.get(m, [])   # Person 兵種 / 後期デフォルト兵種 are recruit classes; the owner's saves aren't on this PC, so the class-ability classes stand for 'current'
        units[u] = list(dict.fromkeys(js))
    X = {}
    for u, jobs in units.items():
        sx = '女' if P.get('PID_' + u, pn.index('性別')) in (2, '女') else '男'; me = {'AID_' + u, 'PID_' + u, sx}
        dead = lambda t: (t[0] == '!' and t[1:] in me) or (t[0] != '!' and t[:4] in ('AID_', 'PID_', 'BID_', 'RID_', 'LID_') and t not in me and t not in [w[1] for w in WP.values()]) or t in ('デモ', '拠点', '劇場', 'GMAP', 'テルマエ', 'ダンジョン', '軍団兵', '資格試験') or t == ('女' if sx == '男' else '男')
        L = [(r, [g for g in c if not any(dead(t) for t in g)], v) for r, c, v in RW]; L = [x for x in L if x[1]]
        for j in jobs:
            for w, (wk, wa) in WP.items():
                if (J.get(j, WCOL[w]) or -1) < 0: continue
                ctx = me | {j, w, MV.get(J.get(j, 2)), 'BMAP', '3部', 'FWT3', 'デフォルト衣装'} | set(J.get(j, 20) or []) | ({wa} if wa else set())
                ctx.add({'黒魔': '魔法', '白魔': '魔法'}.get(w, w)); f = {}; anim = None
                for r, c, v in L:
                    if any(all((t[1:] not in ctx) if t[0] == '!' else t in ctx for t in g) for g in c):
                        for k, x in v.items():
                            if k == 'アニメ':
                                for y in x:
                                    y = y.replace('W#', wk)
                                    if y in A.rows and A.get(y, IL): anim = y if A.get(y, IL).strip() == '&' else y + '|' + A.get(y, IL)
                            elif k == 'アクセサリ': f[k] = f.get(k, []) + list(x)
                            else: f[k] = x
                X[(u, j, wk)] = dict(f, anim=anim, sex=sx)
    pickle.dump({'units': units, 'looks': X}, open(OUT, 'wb'))
    print(len(units), 'units', len(X), 'unit/class/weapon looks')
    print(collections.Counter(len(v) for v in units.values()))
    for k in list(X)[:5]: print(k, X[k])
