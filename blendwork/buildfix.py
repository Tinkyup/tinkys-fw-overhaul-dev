"""picks.json -> fixes.json for capework/clothfix.py and p1rec/clothfix_rows.py.
New names, same length as the source: CD_xxxy -> CD_xxxr; CD_xxx -> CD_zxx (first digit -> z). Classes: every class-ability class
of the unit that wears this body in units.pkl, minus classes that already wear a mount copy (mount_variant_rows.py)."""
import json, pickle, sys
sys.path[:0] = ['/home/claude/blendwork']
P = json.load(open('/home/claude/blendwork/picks.json')); D = pickle.load(open('/home/claude/blendwork/units.pkl', 'rb'))
SKIP = set(sys.argv[1:])
TAKEN = {('カイ', j) for j in ('JID_飛駝兵', 'JID_騎甲駝兵', 'JID_カラドリオス')} | {('ライサンダー', 'JID_グレートナイト'), ('ウルタンド', 'JID_ホーリーランサー'), ('フィアナ', 'JID_バイヴ・カハ')}
AID = lambda u: 'AID_' + u
out = []
for k, v in P.items():
    if k in SKIP: continue
    u, body = k.split('_', 1)
    if body.endswith('q'): continue   # mount copies: changed in mount_variant.py itself
    F = pickle.load(open('/home/claude/blendwork/fix/%s.pkl' % k, 'rb'))
    c = F['combos'][int(v['pick'])][1] if v['pick'].isdigit() else F['C'][eval(v['pick'])]
    st = {n: o['cloth_param'][1] for n, o in c.get('ovr', {}).items() if 'cloth_param' in o}
    rad = [n for n, o in c.get('ovr', {}).items() if 'cloth_radius' in o]
    assert not rad, (k, 'cloth_radius not writable')
    new = body[:-1] + 'r' if body[-1] == 'y' else 'CD_z' + body[4:]
    assert len(new) == len(body)
    jids = sorted({j for (uu, j, W), L in D['looks'].items() if uu == u and (L.get('体モデル') or '').split('(')[0] in (body, new) and (u, j) not in TAKEN})
    out.append({'unit': u, 'src': body, 'new': new, 'jids': jids, 'Q': {r: q.tolist() for r, q in c.get('Q', {}).items()}, 'stiff': st,
                'bcol': {n: [float(x) for x in rl] for n, rl in c.get('bcol', {}).items()}, 'model': [v['base'], v['after']], 'pick': v['pick']})
json.dump(out, open('/home/claude/blendwork/fixes.json', 'w'), ensure_ascii=False, indent=1)
for f in out: print(f['unit'], f['src'], '->', f['new'], f['jids'], 'Q', list(f['Q']), 'stiff', f['stiff'], 'cols', f['bcol'], f['model'])
# owner 2026-12-09 ("some models have twitching issues"): blendwork/detwitch.py found the parts that make the cloth twitch in the
# animated cloth step; dtscore.py re-scored what was left. 'revert' drops the copy (the class wears the original file again), 'trim'
# keeps only the twitch-free parts.
import os
if os.path.exists('/home/claude/blendwork/detwitch.json'):
    DT = json.load(open('/home/claude/blendwork/detwitch.json')); keep_out = []
    for f in out:
        d = DT.get(f['new'])
        if not d: keep_out.append(f); continue
        if d['decision'] == 'revert': print('detwitch: reverted', f['new']); continue
        kp = {tuple(x) for x in d['keep']}
        f['Q'] = {n: q for n, q in f['Q'].items() if ('Q', n) in kp}; f['bcol'] = {n: c for n, c in f['bcol'].items() if ('bcol', n) in kp}
        f['stiff'] = {n: s for n, s in f['stiff'].items() if ('stiff', n) in kp}; f['model'] = [f['model'][0], d['after']]; f['detwitch'] = d['removed']
        print('detwitch: trimmed', f['new'], 'removed', d['removed']); keep_out.append(f)
    out = keep_out; json.dump(out, open('/home/claude/blendwork/fixes.json', 'w'), ensure_ascii=False, indent=1)
