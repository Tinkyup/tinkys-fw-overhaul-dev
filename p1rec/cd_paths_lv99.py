"""Owner 2026-12-06: "In my 000 save folder, recalculate affect units' lv99 stats for all clear data saves" - after
class_paths.py (Caladrius / Dancer / Blacksmith growth paths from Lv 45; Caladrius lost Combat Arts +1).
For every save file with clear data: each clear-roster record whose class is JID_カラドリオス / JID_カラドリオス下馬 /
JID_踊り子 / JID_鍛冶師 gets its stats recalculated with cd_lv99.py's formula and its current data (Skill.bin now has the
paths): gains = sum over level-ups 1->99 of (personal + class + carried mount at bond 5 + skill growth with level
conditions) / 100, remainder -> progress byte, capped as cd_lv99.py does; current HP = new max HP. Level / exp are not
changed (the records are Lv 99; asserted). Every other record and every other byte is unchanged (snapshot compared:
only the stat block 26..67 of the planned records may differ).
Also reported (not changed): equipped combat arts count of every Caladrius unit (clear roster and live army).
usage: cd_paths_lv99.py <in dir> <out dir>   (never writes the input)"""
import sys, os, struct, json, shutil, importlib.util
spec = importlib.util.spec_from_file_location('cd', '/home/claude/p1rec/cd_lv99.py'); cd = importlib.util.module_from_spec(spec)
sys.argv, _argv = ['cd_lv99.py', '--none'], sys.argv; spec.loader.exec_module(cd); sys.argv = _argv
core, H, P, J = cd.core, cd.H, cd.P, cd.J
AFF = {'JID_カラドリオス', 'JID_カラドリオス下馬', 'JID_踊り子', 'JID_鍛冶師'}
CAL = {H('JID_カラドリオス'), H('JID_カラドリオス下馬')}
def run(src, dst):
    raw = open(src, 'rb').read()
    try: p = bytearray(core.unpack(raw)); core.SaveTree.read(p)
    except Exception as e: return 'not a save: %s' % e
    r = cd.route_lists(p)
    if r is None: return 'no clear data node'
    f, T, i, ks, L = r; slot = max(range(9), key=lambda j: len(L[j]))
    if not L[slot]: return 'clear data empty'
    before = cd.snapshot(p); rows = []; plan = set()
    for u in L[slot]:
        jid = cd.JH.get(u.klass)
        if jid not in AFF: continue
        pid = cd.PH[u.person]; assert p[u.start + 59] == cd.LV, (pid, p[u.start + 59])
        g = core.gear(f, u); mid = cd.MH[g.ride.id & 0xffffffff] if g and g.ride else None
        gains, prog = cd.sim(pid, jid, mid, cd.unit_sids(pid, jid, u.skill_lists), cd.LV)
        for s in range(9):
            b = P.get(pid, 41 + s) + J.get(jid, 23 + s); cap = min(P.get(pid, 98 + s), J.get(jid, 45 + s))
            if b + gains[s] > cap: gains[s] = cap - b; prog[s] = 0
        old = [P.get(pid, 41 + s) + J.get(jid, 23 + s) + u.stats[s] for s in range(9)]
        for s in range(9): struct.pack_into('<h', p, u.start + 37 + 2 * s, gains[s]); p[u.start + 26 + s] = prog[s]
        struct.pack_into('<h', p, u.start + 64, P.get(pid, 41) + J.get(jid, 23) + gains[0])
        new = [P.get(pid, 41 + s) + J.get(jid, 23 + s) + gains[s] for s in range(9)]
        rows.append((pid, jid, mid, old, new)); plan.add((u.person, bytes(p[u.start + 18:u.start + 26])))
    core.SaveTree.read(p); after = cd.snapshot(p); assert len(after) == len(before)
    for v0, v1 in zip(before, after):
        assert v0[:7] == v1[:7], 'record changed outside stats'
        if v0[0] not in plan: assert v0[7] == v1[7], 'unplanned stat change'
    arts = []
    f = core.SaveFile(p)
    for u in f.units():
        if u.klass in CAL: arts.append((cd.PH.get(u.person), len(u.skill_lists[0])))
    os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(core.pack(raw, p))
    assert bytearray(core.unpack(open(dst, 'rb').read())) == p
    return dict(rows=rows, caladrius_arts=arts)
if __name__ == '__main__':
    ind, outd = sys.argv[1], sys.argv[2]; rep = {}
    for fn in sorted(os.listdir(ind)):
        src = os.path.join(ind, fn)
        if not os.path.isfile(src): continue
        res = run(src, os.path.join(outd, fn)); rep[fn] = res
        if isinstance(res, str): os.makedirs(outd, exist_ok=True); shutil.copy2(src, os.path.join(outd, fn)); print(fn, res); continue
        print(fn, 'records', len(res['rows']), 'changed', sum(1 for r in res['rows'] if r[3] != r[4]), 'caladrius arts', sorted(set(res['caladrius_arts'])))
    json.dump(rep, open(os.path.join(outd, '..', 'cd_paths_report.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
