"""Lysander, Great Knight (CD_045q): left cape flap Ml_ vs the left arm collider radius (owner 2026-12-09: "left cape puffing up looks off, no clipping with the arm anymore tho").
Per radius: Ml_ hits (inside body), how far Ml_ stands out from the body (mean horizontal distance of its vertices from the spine), its mean height."""
import sys, os, glob, numpy as np, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork']
import survey
KEYS = [k for k, L in survey.D['looks'].items() if k[0] == 'ライサンダー' and k[1] == 'JID_グレートナイト']
POSES = [('IdleLoop', 0.), ('IdleLoop', .5), ('Attack1', .2), ('AttackC', .15)]
def run(a):
    r, k = a; out = '/home/claude/blendwork/puff/%s_%s' % (r, k[2]); os.makedirs(out, exist_ok=True)
    res = survey.one({'key': k, 'body': 'CD_045q', 'poses': POSES, 'bcol': {'Jnt_L_Arm1': [r, .24], 'Jnt_L_Arm2': [r, .24]}})
    return r, k, {p: v.get('Ml_') if isinstance(v, dict) else v for p, v in res['poses'].items()}
def puff(r, k):
    survey.DUMP.clear()
    D = '/home/claude/blendwork/dump'; import shutil; shutil.rmtree(D, ignore_errors=True)
    survey.one({'key': k, 'body': 'CD_045q', 'poses': POSES, 'bcol': {'Jnt_L_Arm1': [r, .24], 'Jnt_L_Arm2': [r, .24]}, 'dump': {k: {p: '__Ml_' for p in POSES}}})
    o = []
    for f in sorted(glob.glob(D + '/*.npz')):
        z = np.load(f); C = z['cape'].reshape(-1, 3); B = z['body'].reshape(-1, 3); c = np.median(B, 0)
        o.append((os.path.basename(f)[-14:-4], round(float(np.linalg.norm((C - c)[:, [0, 2]], axis=1).mean()), 3), round(float(C[:, 1].mean()), 3), len(z['hit'])))
    return o
if __name__ == '__main__':
    k = [x for x in KEYS if x[2] == 'W2'][0]
    for r in (0.055, 0.07, 0.085, 0.1, 0.12):
        print(r, puff(r, k), flush=True)
def puff2(r1, r2, k):
    D = '/home/claude/blendwork/dump'; import shutil; shutil.rmtree(D, ignore_errors=True)
    survey.one({'key': k, 'body': 'CD_045q', 'poses': POSES, 'bcol': {'Jnt_L_Arm1': [r1, .24], 'Jnt_L_Arm2': [r2, .24]}, 'dump': {k: {p: '__Ml_' for p in POSES}}})
    o = []
    for f in sorted(glob.glob(D + '/*.npz')):
        z = np.load(f); C = z['cape'].reshape(-1, 3); B = z['body'].reshape(-1, 3); c = np.median(B, 0)
        o.append((os.path.basename(f)[-14:-4], round(float(np.linalg.norm((C - c)[:, [0, 2]], axis=1).mean()), 3), round(float(C[:, 1].mean()), 3), len(z['hit'])))
    return o
