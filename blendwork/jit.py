"""Twitch check (owner 2026-12-09: "some models have twitching issues"): the cloth step is run 400, 401 and 402 steps from the same start;
a settled chain barely moves between them, a chain caught between colliders keeps jumping. Score per settle call = max particle move per
step (m) over the last two steps. Source body vs written copy, same looks and poses.
usage: jit.py [new-name ...] -> blendwork/jit.json"""
import sys, json, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import numpy as np, pycloth, survey
_orig = pycloth.run; REC = []
def _run(N, steps, *a):
    x = np.array(_orig(N, steps, *a)); y = np.array(_orig(N, steps + 1, *a)); z = np.array(_orig(N, steps + 2, *a))
    REC.append(float(max(np.abs(y - x).max(), np.abs(z - y).max()))); return x.tolist()
pycloth.run = _run
POS = [('IdleLoop', 0.), ('IdleLoop', .5), ('Attack1', .2)]
def job(a):
    key, body = a; REC.clear(); r = survey.one({'key': key, 'body': body, 'poses': POS}); return list(REC), r.get('err')
if __name__ == '__main__':
    F = json.load(open('/home/claude/blendwork/fixes.json')); D = survey.D
    F = [f for f in F if not sys.argv[1:] or f['new'] in sys.argv[1:]]
    jobs = []
    for f in F:
        ks = sorted(k for k in D['looks'] if k[0] == f['unit'] and k[1] in f['jids'])[:3]
        for k in ks: jobs += [(k, f['src']), (k, f['new'])]
    with mp.Pool(12) as P: R = P.map(job, jobs)
    out = {}
    for (k, body), (rec, err) in zip(jobs, R): out.setdefault(repr(k), {})[body] = {'rec': rec, 'err': err}
    json.dump(out, open('/home/claude/blendwork/jit.json', 'w'), ensure_ascii=False)
    for f in F:
        a = [v for k, v in out.items() if eval(k)[0] == f['unit']]
        s = [max(x[f['src']]['rec'] or [0]) for x in a if f['src'] in x]; n = [max(x[f['new']]['rec'] or [0]) for x in a if f['new'] in x]
        print(f['unit'], f['src'], '->', f['new'], 'src max %.4f' % max(s or [0]), 'new max %.4f' % max(n or [0]), flush=True)
