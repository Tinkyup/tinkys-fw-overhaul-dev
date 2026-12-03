"""Unique class abilities v2: designed from the skill effect table (効果 ids 3/4/5/9/10/21/22/23/25/26/27/29/32/39/40/41/50),
granted combat effects, status-on-hit, auras, condition slots, trigger % and custom stat blocks. Each is a class-type
skill (種類 11, 表示 12 like the game's own class skills), forced on one unit, gated by that unit's designated-class marker.
Run on the files as they were before the first unique-ability build (p1rec/*.before_ucls.*). Spec: ucls2_spec.py"""
import sys, struct, zstandard, json, textwrap, re
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/p1rec')
from sk import SK
import msbtx
from ucls2_spec import S2, ICON2
src_ = open('/home/claude/p1rec/build_unit_class_abilities.py').read(); exec('CLS = ' + src_.split('CLS = ')[1].split('\nfor f in')[0])
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
S = SK(G + 'GameData/Skill.bin'); P = SK(G + 'GameData/Person.bin')
assert not [k for k in S.rows if k and 'FW_ucls' in k], 'restore the before_ucls backups first'
ST = {'Atk': (57, 58), 'Shld': (59, 60), 'Prt': (59,), 'Rsl': (60,), 'Hit': (61,), 'Avo': (62,), 'Crit': (63,), 'Ddg': (64,), 'AS': (65,),
      'HP': (75,), 'Str': (76,), 'Mag': (77,), 'Dex': (78,), 'Spd': (79,), 'Lck': (80,), 'Def': (81,), 'Res': (82,), 'Cha': (83,), 'Mov': (85,)}
CODE = {'Str': 1001, 'Mag': 1002, 'Dex': 1003, 'Spd': 1004, 'Lck': 1005, 'Def': 1006, 'Res': 1007, 'Cha': 1008}
base = lambda s: s.rstrip('＋')
def stats(sid, st):
    for j in list(range(57, 66)) + list(range(75, 86)): S.num(sid, j, 0)
    for n, v in st.items():
        for j in ST[n]: S.num(sid, j, v)
def clr(sid, j): S.K.ptr.pop(S.o(sid) + S.F[j][3], None)
def frame(sid, nl, hl, icon=None):
    S.sptr(sid, 0, nl); S.sptr(sid, 2, hl); clr(sid, 1); S.strs(sid, 3, [])
    if icon: S.sptr(sid, 154, icon)
def vis(s): return sum(2 if ord(c) > 0x2e7f else 1 for c in s)
def wrap_en(t): return textwrap.wrap(t, 52)
def wrap_cn(t):
    parts = [p for p in re.split(r'(?<=[，。）])', t) if p]; lines = ['']
    for p in parts:
        if lines[-1] and vis(lines[-1] + p) > 44: lines.append('')
        lines[-1] += p
    return [l.rstrip('，') + ('，' if l.endswith('，') else '') for l in lines]
def fit(lines, long_, short, mx, sep):
    if len(lines) <= 2: return lines + [long_]
    assert len(lines) == 3, lines
    if vis(lines[-1] + short) <= mx: return lines[:-1] + [lines[-1] + short]
    for j in range(2):
        if vis(lines[j] + sep + lines[j + 1]) <= mx: return lines[:j] + [lines[j] + sep + lines[j + 1]] + lines[j + 2:] + [long_]
    raise SystemExit(('cannot fit', lines))
M = {l: msbtx.load(G + f'Msg/{l}/Skill.msbt.zst')[0] for l in ('USen', 'CNzh')}
rows = []
for name, (pid, en, cn, bs, md, ten, tcn, note) in S2.items():
    src = 'SID_' + bs; assert src in S.rows, src
    assert not S.get(src, 119), (name, 'base has co-learned helpers')
    forced = list(P.get(pid, 13) or []); old = [s for s in forced if s.startswith('SID_FW_cls_')]; assert len(old) == 1, (name, forced)
    cj = old[0][len('SID_FW_cls_'):]; mk = S.get(old[0], 30)[0][0]; cen, ccn = CLS[cj]
    ident = P.get(pid, 1); sid = 'SID_FW_ucls_' + pid[4:]; S.clone(src, sid)
    nl, hl = 'MSID_FW_UCls_' + ident, 'MSID_H_FW_UCls_' + ident
    frame(sid, nl, hl, ICON2[name])
    S.num(sid, 8, 11); S.num(sid, 12, 0); S.num(sid, 13, 0); S.num(sid, 15, 0); S.num(sid, 140, 12); clr(sid, 122)
    if 'val' in md: S.val(sid, md['val'])
    if 'st' in md: stats(sid, md['st'])
    if 'cv' in md: S.num(sid, md['cv'][0], md['cv'][1])
    if 'trig' in md:
        slot = next((a for a in (23, 27) if S.get(sid, a) in (1016, 1017)), None)
        if md['trig'] == 'none':
            for j in range(3): S.num(sid, slot + j, 0)
        else:
            if slot is None: slot = next(a for a in (23, 27) if S.get(sid, a) == 0)
            S.num(sid, slot, 1017 if md['trig'][1] else 1016); S.num(sid, slot + 1, 5); S.num(sid, slot + 2, CODE[md['trig'][0]])
    req = md['req'] if 'req' in md else [list(x) for x in (S.get(src, 30) or [])]
    req = [[y for y in x] + ([mk] if mk not in x else []) for x in req] if req else [[mk]]
    S.nested(sid, 30, req)
    S.nested(sid, 31, [list(x) for x in (S.get(src, 31) or []) if not any(base(y) == base(src) for y in x)])
    if 'eff' in md: S.strs(sid, 120, md['eff'])
    if 'aura' in md or 'canto' in md:
        h0 = S.get(src, 120)[0]; h = 'SID_[e]FW_ucls_' + pid[4:]; S.clone(h0, h); frame(h, nl, hl)
        if 'aura' in md: stats(h, md['aura']); S.num(sid, 47, md['outer'])
        else: S.val(h, md['canto'])
        S.strs(sid, 120, [h])
    P.strs(pid, 13, [sid if s == old[0] else s for s in forced])
    for lang, m in M.items():
        if lang == 'USen':
            an = 'an' if cen[0] in 'AEIO' else 'a'
            lines = fit(wrap_en(ten), ('Only works as %s.' % cen) if cen.startswith('The ') else ('Only works as %s %s.' % (an, cen)), ' (%s only)' % cen, 55, ' ')
        else:
            lines = fit(wrap_cn(tcn), '仅在职业为%s时生效。' % ccn, '（仅限%s）' % ccn, 47, '')
        assert len(lines) <= 3 and all(vis(l) <= (55 if lang == 'USen' else 47) for l in lines), (name, lines)
        for lab, txt in ((nl, en if lang == 'USen' else cn), (hl, '\n'.join(lines))):
            b = (txt + '\x00').encode()
            if lab in m.labels: m.texts[m.labels[lab]] = b
            else: m.add(lab, b, 'MSID_FWMOD_NimbleAvoid' if lab == nl else 'MSID_H_FWMOD_NimbleAvoid')
    rows.append([name, cen, en, cn, ten, note, sid, bs])
S.save(G + 'GameData/Skill.bin'); P.save(G + 'GameData/Person.bin')
C = zstandard.ZstdCompressor(level=19)
for lang, m in M.items(): open(G + f'Msg/{lang}/Skill.msbt.zst', 'wb').write(C.compress(m.encode()))
json.dump(rows, open('/home/claude/p1rec/ucls2_sheet.json', 'w'), ensure_ascii=False)
print(len(rows), 'built')
