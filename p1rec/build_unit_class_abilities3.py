"""Unique class abilities v3: two-part. Row A = visible class-type skill (種類 11, 表示 12) carrying the name, icon and the
full description; row B = engine row for the second mechanic (種類 0, 表示 4 like the game's [非表示] rows). Both forced on
the unit and gated by its designated-class marker. Run on the pre-ability backups. Spec: ucls3_spec.py"""
import sys, struct, zstandard, json, textwrap, re
sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/p1rec')
from sk import SK
import msbtx
from ucls3_spec import U3, U3N
from ucls2_spec import S2
src_ = open('/home/claude/p1rec/build_unit_class_abilities.py').read(); exec('CLS = ' + src_.split('CLS = ')[1].split('\nfor f in')[0])
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
S = SK(G + 'GameData/Skill.bin'); P = SK(G + 'GameData/Person.bin')
assert not [k for k in S.rows if k and 'FW_ucls' in k], 'restore the before_ucls backups first'
ICONS = {S.get(k, 154) for k in S.rows if k and S.get(k, 154)}
ST = {'Atk': (57, 58), 'Shld': (59, 60), 'Hit': (61,), 'Avo': (62,), 'Crit': (63,), 'Ddg': (64,), 'AS': (65,),
      'HP': (75,), 'Str': (76,), 'Mag': (77,), 'Dex': (78,), 'Spd': (79,), 'Lck': (80,), 'Def': (81,), 'Res': (82,), 'Cha': (83,), 'Mov': (85,)}
CODE = {'Str': 1001, 'Mag': 1002, 'Dex': 1003, 'Spd': 1004, 'Lck': 1005, 'Def': 1006, 'Res': 1007, 'Cha': 1008}
base = lambda s: s.rstrip('＋')
def stats(sid, st):
    for j in list(range(57, 66)) + list(range(75, 86)): S.num(sid, j, 0)
    for n, v in st.items():
        for j in ST[n]: S.num(sid, j, v)
def clr(sid, j): S.K.ptr.pop(S.o(sid) + S.F[j][3], None)
def frame(sid, nl, hl):
    S.sptr(sid, 0, nl); S.sptr(sid, 2, hl); clr(sid, 1); S.strs(sid, 3, [])
def build(sid, part, mk, nl, hl, visible):
    src = 'SID_' + part['base']; md = part['mods']; assert src in S.rows and not S.get(src, 119), src
    S.clone(src, sid); frame(sid, nl, hl); assert part['icon'] in ICONS, part['icon']; S.sptr(sid, 154, part['icon'])
    S.num(sid, 8, 11 if visible else 0); S.num(sid, 140, 12 if visible else 4); S.num(sid, 12, 0); S.num(sid, 13, 0); S.num(sid, 15, 0); clr(sid, 122)
    if 'val' in md: S.val(sid, md['val'])
    if 'st' in md: stats(sid, md['st'])
    if 'czero' in md:
        for j in range(3): S.num(sid, md['czero'] + j, 0)
    if 'trig' in md:
        slot = next((a for a in (23, 27) if S.get(sid, a) in (1016, 1017)), None)
        if md['trig'] == 'none':
            for j in range(3): S.num(sid, slot + j, 0)
        else:
            if slot is None: slot = next(a for a in (23, 27) if S.get(sid, a) == 0)
            S.num(sid, slot, 1017 if md['trig'][1] else 1016); S.num(sid, slot + 1, 5); S.num(sid, slot + 2, CODE[md['trig'][0]])
    req = md['req'] if 'req' in md else [list(x) for x in (S.get(src, 30) or [])]
    S.nested(sid, 30, [[y for y in x] + ([mk] if mk not in x else []) for x in req] if req else [[mk]])
    S.nested(sid, 31, md['inv'] if 'inv' in md else [list(x) for x in (S.get(src, 31) or []) if not any(base(y) == base(src) for y in x)])
    if 'eff' in md: S.strs(sid, 120, md['eff'])
    if 'aura' in md or 'canto' in md or 'helper' in md:
        h0 = S.get(src, 120); assert len(h0) == 1 and not (S.get(h0[0], 120) or []), (src, h0)
        h = sid + '[h]'; S.clone(h0[0], h); frame(h, nl, hl)
        if 'aura' in md: stats(h, md['aura']); S.num(sid, 47, md['outer'])
        elif 'helper' in md:
            stats(h, md['helper'])
            if 'stack' in md: S.num(h, 49, md['stack'])
        else: S.val(h, md['canto'])
        S.nested(h, 31, [])
        S.strs(sid, 120, [h])
def vis(s): return sum(2 if ord(c) > 0x2e7f else 1 for c in s)
def wrap_cn(t, w=46):
    parts = [p for p in re.split(r'(?<=[，。）])', t) if p]; lines = ['']
    for p in parts:
        if lines[-1] and vis(lines[-1] + p) > w: lines.append('')
        lines[-1] += p
    return lines
def fit(lines, long_, short, mx):
    if len(lines) <= 2: return lines + [long_]
    assert len(lines) == 3 and vis(lines[-1] + short) <= mx, (lines, short)
    return lines[:-1] + [lines[-1] + short]
M = {l: msbtx.load(G + f'Msg/{l}/Skill.msbt.zst')[0] for l in ('USen', 'CNzh')}
rows = []
for name, (A, B) in U3.items():
    pid, en, cn = S2[name][0], U3N[name][0], U3N[name][1]
    forced = list(P.get(pid, 13) or []); old = [s for s in forced if s.startswith('SID_FW_cls_')]; assert len(old) == 1, (name, forced)
    cj = old[0][len('SID_FW_cls_'):]; mk = S.get(old[0], 30)[0][0]; cen, ccn = CLS[cj]
    ident = P.get(pid, 1); sa = 'SID_FW_ucls_' + pid[4:]; sb = 'SID_[e]FW_ucls_' + pid[4:]
    nl, hl = 'MSID_FW_UCls_' + ident, 'MSID_H_FW_UCls_' + ident
    build(sa, A, mk, nl, hl, True); build(sb, B, mk, nl, hl, False)
    i = forced.index(old[0]); P.strs(pid, 13, forced[:i] + [sa, sb] + forced[i + 1:])
    ten = A['en'] + ' ' + B['en']; tcn = A['cn'] + B['cn']
    for lang, m in M.items():
        if lang == 'USen':
            an = 'an' if cen[0] in 'AEIO' else 'a'
            lines = fit(textwrap.wrap(ten, 54), ('Only works as %s.' % cen) if cen.startswith('The ') else ('Only works as %s %s.' % (an, cen)), ' (%s only)' % cen, 55)
        else:
            lines = fit(wrap_cn(tcn), '仅在职业为%s时生效。' % ccn, '（仅限%s）' % ccn, 47)
        assert len(lines) <= 3 and all(vis(l) <= (55 if lang == 'USen' else 47) for l in lines), (name, lines)
        for lab, txt in ((nl, en if lang == 'USen' else cn), (hl, '\n'.join(lines))):
            b = (txt + '\x00').encode()
            if lab in m.labels: m.texts[m.labels[lab]] = b
            else: m.add(lab, b, 'MSID_FWMOD_NimbleAvoid' if lab == nl else 'MSID_H_FWMOD_NimbleAvoid')
    rows.append([name, cen, en, cn, A['en'], B['en'], A['key'], B['key']])
S.save(G + 'GameData/Skill.bin'); P.save(G + 'GameData/Person.bin')
C = zstandard.ZstdCompressor(level=19)
for lang, m in M.items(): open(G + f'Msg/{lang}/Skill.msbt.zst', 'wb').write(C.compress(m.encode()))
json.dump(rows, open('/home/claude/p1rec/ucls3_sheet.json', 'w'), ensure_ascii=False)
print(len(rows), 'built;', len([k for k in S.rows if k and 'FW_ucls' in k]), 'rows')
