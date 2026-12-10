"""Cai front panel on Caladrius, round 2 (owner 2026-12-10: "it is still clipping, either make it shorter / or make it lie on top of the saddle";
confirmed: the front tunic panel). Variants via cai_tuck.job; W1 / W2 idle, frames 0 and 0.5."""
import sys, collections, multiprocessing as mp, numpy as np
sys.path[:0] = ['/home/claude/blendwork']
import cai_tuck
VAR = [('a_ship', 20, .3, 1, (.9, .35)), ('b_k20', 20, .3, 1, (.9, .2)), ('c_k10', 20, .3, 1, (.9, .1)), ('d_95k15', 20, .3, 1, (.95, .15)),
       ('e_60k35', 60, .3, 1, (.9, .35)), ('f_75k35', 75, .3, 1, (.9, .35)), ('g_90k35', 90, .3, 1, (.9, .35)), ('h_75k50', 75, .3, 1, (.9, .5)), ('i_90k50', 90, .3, 1, (.9, .5))]
if __name__ == '__main__':
    import os, shutil; shutil.rmtree(cai_tuck.OUT, ignore_errors=True); os.makedirs(cai_tuck.OUT)
    V = [(t + '_%s_%d' % (w, fr * 100), th, s, w, 0., mc, fr, sk) for t, th, s, mc, sk in VAR for w in ('W1', 'W2') for fr in (0, .5)]
    S = collections.defaultdict(list)
    with mp.Pool(12) as P:
        for r in P.imap(cai_tuck.job, V): S[r[0].split('_W')[0]].append(r[1:]); print(r, flush=True)
    for k, x in S.items(): print('SUM', k, 'inside avg %.1f max %.1f' % (np.mean([a[0] for a in x]), max(a[0] for a in x)), 'tip fwd %.2f' % np.mean([a[1] for a in x]), 'low %.2f' % np.mean([a[2] for a in x]))
