"""Halvin Battlemaster axe idle (owner 2026-12-10: "halvin hand axe still clipping. are you able to try a different pose for battlemaster?").
Scores the W3 idle clips of every female infantry set on her shipped Battlemaster body CD_054r: axe-axis crossings of each cloth group
(bare / 3 cm tube) over 8 IdleLoop + 4 IdleDLoop frames, and cloth % inside the body."""
import sys, multiprocessing as mp
sys.path[:0] = ['/home/claude/blendwork', '/mnt/c/Users/cheng/AppData/Local/Temp']
import survey
KEY = ('ハルヴィン', 'JID_バトルマスター', 'W3'); SETS = ['378FA', '414FA', '021FA', '103FA', '314FA', '342FA', '344FA', '999FA']
POSES = [('IdleLoop', i / 8) for i in range(8)] + [('IdleDLoop', i / 4) for i in range(4)]
def job(s):
    survey.D['looks'][KEY] = dict(survey.D['looks'][KEY], anim='AB_%s_W3' % s)
    R = survey.one({'key': KEY, 'body': 'CD_054r', 'poses': POSES}); cx = cx3 = 0; bi = []; n = 0; per = {}
    for p, res in R['poses'].items():
        if not isinstance(res, dict): continue
        n += 1
        for g, (rb, rm, wx, nv) in res.items():
            c = sum(a[1] for a in wx); c3 = sum(a[2] for a in wx); cx += c; cx3 += c3; bi.append(rb)
            if c3: per[g] = per.get(g, 0) + c3
    return s, n, cx, cx3, round(sum(bi) / max(len(bi), 1), 2), per, R.get('err')
if __name__ == '__main__':
    with mp.Pool(8) as P:
        for r in P.imap(job, SETS): print(*r, flush=True)
