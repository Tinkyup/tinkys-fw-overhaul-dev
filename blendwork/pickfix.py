"""summarise blendwork/fix/*.pkl: base score vs the best candidate (singles and combos), per group"""
import pickle, glob, os, sys
for f in sorted(glob.glob('/home/claude/blendwork/fix/*.pkl')):
    F = pickle.load(open(f, 'rb')); s0 = F['base']
    allc = [(v[0], v[1], 'single', k) for k, v in F['single'].items()] + [(sc[0], sc[1], 'combo', i) for i, (sc, c) in enumerate(F['combos'])]
    allc = [c for c in allc if all(c[1].get(g, 0) <= s0[1].get(g, 0) + 5 for g in s0[1])]   # no group made worse
    b = min(allc, key=lambda c: c[0]) if allc else None
    print(os.path.basename(f)[:-4], 'base', s0[0], '->', b[0] if b else '-', b[2:] if b else '', {g: (s0[1].get(g), b[1].get(g)) for g in s0[1] if s0[1].get(g)} if b else '')
# picks.json: the chosen candidate per (unit, body), for fixview / fixes.json
import json
P_ = {}
for f in sorted(glob.glob('/home/claude/blendwork/fix/*.pkl')):
    F = pickle.load(open(f, 'rb')); s0 = F['base']
    allc = [(v[0], repr(k)) for k, v in F['single'].items() if all(v[1].get(g, 0) <= s0[1].get(g, 0) + 5 for g in s0[1])] + \
           [(sc[0], str(i)) for i, (sc, c) in enumerate(F['combos']) if all(sc[1].get(g, 0) <= s0[1].get(g, 0) + 5 for g in s0[1])]
    if allc: b = min(allc); P_[os.path.basename(f)[:-4]] = {'pick': b[1], 'base': s0[0], 'after': b[0]}
json.dump(P_, open('/home/claude/blendwork/picks.json', 'w'), ensure_ascii=False, indent=1)
