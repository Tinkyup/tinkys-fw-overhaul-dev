"""Castor's learnset: every weapon / rank line his own (not Centurio's). For each skill type the picks are taken from
what the game teaches at that rank, and the set must differ from every other unit's set for that type."""
import sys, struct, itertools
sys.path.insert(0, '/tmp')
from lidlib import *
LID = 'LID_カストール'
pool = collections.defaultdict(dict); tup = collections.defaultdict(dict)
for L in units:
    if L == LID: continue
    by = collections.defaultdict(list)
    for r in dump(L):
        if r[0] == 0 and r[3]: pool[(r[1], r[2])].setdefault(nm(r[3]), r[3]); by[r[1]].append((r[2], r[3]))
    for ty, v in by.items(): tup[ty][L] = tuple(s for _, s in sorted(v))
PREF = {2: {3: ['Smash'], 5: ['Spear Buster', 'Enrage'], 7: ['Devilwind Flurry', 'Battleblade Strike'], 9: ['Double Swing', 'Power Throw']},
        3: {3: ['Warning Shot'], 5: ['Leg Shot', 'Snipe'], 7: ['Arrowcrack', 'Mighty Shot'], 9: ['Calm Call', 'Haphazard']},
        4: {3: ['Cautious Blow'], 5: ['Beatdown', 'One-on-One'], 7: ['Jack Hit', 'Knockout'], 9: ['One-Two Punch', 'Power Combo']},
        5: {3: ['SID_ウィンド'], 5: ['SID_サンダー', 'SID_ブリザー'], 7: ['SID_シェイバー', 'SID_トロン'], 9: ['SID_アイスブレード', 'SID_トロン', 'SID_シェイバー']},
        6: {3: ['SID_ライブ'], 5: ['SID_レスト', 'SID_トーチ'], 7: ['SID_リカバー', 'SID_リブロー'], 9: ['SID_バリアー', 'SID_マジックシールド']},
        12: {3: ['Attack Formation'], 5: ['Lend Speed'], 7: ['Attack Formation+'], 9: ['Lend Speed+'], 11: ['Lend Speed+']},
        8: {3: ['Evasion'], 5: ['Avoid Fatality', 'Positioning'], 7: ['Evasion+'], 11: ['Infantry Canto', 'Pass']},
        10: {3: ['Defense Stance', 'Crit Defense'], 5: ['Spearblock', 'Bowblock'], 7: ['Pursuit Defense', 'Armored Combat+'], 11: ['Strength Fend', 'Dexterity Fend']}}
OWN = {(0, 0, 3): 'SID_両断', (0, 0, 5): 'SID_秘剣', (0, 0, 7): 'SID_疾風の一撃', (0, 0, 9): 'SID_風薙ぎ',
       (0, 1, 3): 'SID_流風槍', (0, 1, 5): 'SID_早突き', (0, 1, 7): 'SID_大一番槍', (0, 1, 9): 'SID_テンペスト'}
for ty, p in PREF.items():
    rks = sorted(p); opts = [[pool[(ty, rk)][n] for n in p[rk]] for rk in rks]
    others = set(tup[ty].values())
    for combo in itertools.product(*opts):
        if combo not in others and len(set(combo)) == len(combo): break
    else: raise SystemExit('no unique set for type %d' % ty)
    for rk, s in zip(rks, combo): OWN[(0, ty, rk)] = s
for ty in (0, 1):
    assert tuple(OWN[(0, ty, rk)] for rk in (3, 5, 7, 9)) not in set(tup[ty].values())
c, b = grp(LID); done = 0
for q in range(c):
    o = b + rs * q; key = tuple(cell(K, o, F[j]) for j in range(3))
    if key[0] != 0: continue
    assert key in OWN, key
    K.set_ptr(o + 40, ('s', OWN[key])); done += 1
assert done == len(OWN), (done, len(OWN))
open(G + 'Growth.bin', 'wb').write(K.encode())
for k in sorted(OWN, key=lambda k: ([0, 1, 2, 3, 4, 5, 6, 12, 8, 10].index(k[1]), k[2])): print(k[1], k[2], nm(OWN[k]), OWN[k])
