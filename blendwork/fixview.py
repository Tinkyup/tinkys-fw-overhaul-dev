"""dump the worst poses of a fixer run, before (b_) and after (a_) a chosen candidate, for bl_render.py (ZOOM=1)
usage: fixview.py <unit> <body> <'combo' index | single key repr> [n poses]"""
import sys, os, re, pickle, shutil, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork']
import survey
unit, body, pick = sys.argv[1], sys.argv[2], sys.argv[3]; npo = int(sys.argv[4]) if len(sys.argv) > 4 else 3
F = pickle.load(open('/home/claude/blendwork/fix/%s_%s.pkl' % (unit, body), 'rb'))
cand = F['combos'][int(pick)][1] if pick.isdigit() else F['C'][eval(pick)]
base = [survey.one({'key': k, 'body': body}) for k in F['keys']]
L = []
for o in base:
    for p, res in o['poses'].items():
        if isinstance(res, dict):
            for g, (rb, rm, wx, n) in res.items(): L.append(((rb + (rm or 0)) * (3 if p[0] == 'IdleLoop' else 1) + 10 * sum(a[1] for a in wx), o['key'], p, g))
L.sort(reverse=True); sel = L[:npo]; print(sel)
D = '/home/claude/blendwork/dump'; shutil.rmtree(D, ignore_errors=True)
for tag, c in (('b', {}), ('a', cand)):
    for s, k, p, g in sel:
        survey.one({'key': k, 'body': body, 'dump': {k: {p: '__' + g}}, 'poses': [p], **c})
    os.makedirs(D + '_' + tag, exist_ok=True)
    for f in os.listdir(D): shutil.move(D + '/' + f, D + '_' + tag + '/' + tag + '_' + f)
os.makedirs(D, exist_ok=True); [shutil.move(D + '_' + t + '/' + f, D + '/' + f) for t in 'ba' for f in os.listdir(D + '_' + t)]
