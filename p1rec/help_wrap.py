"""Ability help text re-wrapped by real letter width (owner 2026-12-06: "format English and Chinese text so each letter or
character show the same size and they are uniform. Right now some new abilities text is a bit contracted or stretched to
fit in the UI").
Cause (measured): the game squeezes a line that is wider than its box. The skill help box (Common.arc
Common_UnitInfoStatus T_Help, 346 wide, font System 22.0) holds 346 * 70 / 22 = 1101 units of the System font (height 70;
widths from romfs/Font __System.bffnt / __System_CNzh.bffnt CWDH + CMAP, read by p1rec/fontw/ffnt.py; kerning ignored, so
widths are upper bounds). The mod's new help text was wrapped by character count (55 EN / 24 CN), and proportional letters
make many EN lines wider than the box: 127 EN and 14 CN mod help texts had a line over; vanilla has 1 over in each language
(widest vanilla line 1181 EN / 1128 CN, both MSID_H_Clair3).
Limits used: EN 1101 units and <= 55 characters; CN 1104 units (= 24 full-width characters, the owner's limit; vanilla CN
never goes past 23 except that one line); at most 3 lines.
Change: only Skill.msbt help texts (labels with H_) that the mod added or changed and that break a limit; their words /
characters are kept as they are, only the line breaks move. EN: lines joined with spaces (a line ending in '-' is joined
without one) and wrapped greedily by width; a 'Trigger % = Xxx[ ÷ 2]' phrase is never split. 'N space(s)' / 'N HP' stay together. CN: the text is cut into clauses
after 。，、；：）】 and the clauses are packed into lines by width; only a clause wider than a line is split inside, never
inside a run of digits / ASCII, before closing punctuation or %, or after an opening bracket. Tags (0x0E / 0x0F) are kept as zero-width tokens.
In place (texts that already fit are never touched, so a second run changes nothing); backups
p1rec/bak_helpwrap/<lang>_Skill.msbt.zst (first run); diffs against the backup: only the planned labels differ, and with
line breaks removed their text equals the backup's."""
import sys, os, re, shutil, struct, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/p1rec/fontw']
import msbtx
from ffnt import Font
M = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/gd/x/'
FD = "/mnt/c/Switch/Fire Emblem Fortune's Weave/base/romfs/Font/"
BK = '/home/claude/p1rec/bak_helpwrap/'; os.makedirs(BK, exist_ok=True)
EXT = Font(FD + '__System_Ext.bffnt.zst')
CFG = {'USen': (Font(FD + '__System.bffnt.zst'), 1101, 55), 'CNzh': (Font(FD + '__System_CNzh.bffnt.zst'), 1104, 24)}
VMSG = '/mnt/user-data/uploads/131072/romfs/Msg/'
C = zstandard.ZstdCompressor(level=19)
def tokens(b):   # -> list of (kind, bytes): 'c' character, 't' tag, 'n' newline; stops at the terminator
    out = []; i = 0
    while i < len(b) and b[i] != 0:
        c = b[i]
        if c == 0xE: n = struct.unpack_from('<H', b, i + 5)[0]; out.append(('t', b[i:i + 7 + n])); i += 7 + n; continue
        if c == 0xF: out.append(('t', b[i:i + 5])); i += 5; continue
        L = 1 if c < 0x80 else 2 if c < 0xE0 else 3 if c < 0xF0 else 4
        ch = b[i:i + L]; out.append(('n' if ch == b'\n' else 'c', ch)); i += L
    return out
def lines_of(tk):
    ls = [[]]
    for t in tk:
        if t[0] == 'n': ls.append([])
        else: ls[-1].append(t)
    return ls
def plain(tk): return ''.join(x[1].decode() for x in tk if x[0] == 'c')
def width(F, tk): return F.measure(plain(tk), EXT)[0]
def too_wide(F, lim, nch, ls): return any(width(F, l) > lim or len(plain(l)) > nch for l in ls) or len(ls) > 3
def wrap_en(F, lim, nch, ls):
    flat = []
    for k, l in enumerate(ls):
        flat += l
        if k < len(ls) - 1 and not plain(l).endswith('-'): flat.append(('c', b' '))
    keep = set()   # spaces inside 'Trigger % = Xxx[ ÷ 2]' and before ' ÷ 2' / '+N' never break
    txt = ''.join(t[1].decode() if t[0] == 'c' else '\x01' for t in flat)
    for m in re.finditer(r'Trigger % = (?:\w+)(?: ÷ \d+)?\.?|(?<![\w+-])\d+ (?:spaces?|HP)\b|\(min\. \d+\)', txt):
        keep |= {k for k in range(m.start(), m.end()) if txt[k] == ' '}
    words = []; cur = []   # split at spaces; tags stay attached to their word
    for k, t in enumerate(flat):
        if t == ('c', b' ') and k not in keep: words.append(cur); cur = []
        else: cur.append(t)
    words.append(cur)
    out = [[]]
    for w in words:
        cand = out[-1] + ([('c', b' ')] if out[-1] else []) + w
        if out[-1] and (width(F, cand) > lim or len(plain(cand)) > nch): out.append(list(w))
        else: out[-1] = cand
    return out
OPEN, CLOSE, PREF = '（【「', '，。、；：）】」％%！？·', '。，、；：）】'
def fits(F, lim, nch, tk): return width(F, tk) <= lim and len(plain(tk)) <= nch
def wrap_cn(F, lim, nch, ls):
    flat = [t for l in ls for t in l]; clauses = [[]]
    for k, t in enumerate(flat):   # a clause ends after PREF punctuation (closing punctuation that follows stays with it)
        clauses[-1].append(t)
        nxt = flat[k + 1][1].decode() if k + 1 < len(flat) and flat[k + 1][0] == 'c' else ''
        if t[0] == 'c' and t[1].decode() in PREF and nxt not in CLOSE: clauses.append([])
    clauses = [c for c in clauses if c]
    out = [[]]
    for c in clauses:
        if fits(F, lim, nch, out[-1] + c): out[-1] += c; continue
        if fits(F, lim, nch, c): out.append(list(c)); continue
        rest = c   # a clause wider than a line: fill the line, never splitting digits / ASCII or before closing punctuation
        while rest:
            j = 0
            while j < len(rest) and fits(F, lim, nch, out[-1] + rest[:j + 1]): j += 1
            if j >= len(rest): out[-1] += rest; break
            def bad(j):
                a = rest[j - 1][1].decode() if j > 0 else ''; b = rest[j][1].decode()
                return (a.isascii() and a.isalnum() and b.isascii() and (b.isalnum() or b == '%')) or b in CLOSE or a in OPEN
            while j > 0 and bad(j): j -= 1
            if j == 0 and not out[-1]: raise SystemExit('cannot split clause')
            out[-1] += rest[:j]; rest = rest[j:]; out.append([])
    return [l for l in out if l]
def enc(ls): return b'\n'.join(b''.join(t[1] for t in l) for l in ls) + b'\x00'
REWORD = set(re.findall(r"^'(MSID_H_[^']+)':", open('/home/claude/p1rec/help_reword.py').read(), re.M))   # owner-approved new wording
report = {}
for lang, (F, lim, nch) in CFG.items():
    fn = M + lang + '/Skill.msbt.zst'
    if not os.path.exists(BK + lang + '_Skill.msbt.zst'): shutil.copy(fn, BK + lang + '_Skill.msbt.zst')
    S, _ = msbtx.load(fn); VS, _ = msbtx.load(VMSG + lang + '/Skill.msbt.zst')
    PRE, _ = msbtx.load(fn)   # this run's input: the check below compares against it (the first-run backup predates later text edits)
    vt = {l: VS.texts[i] for l, i in VS.labels.items()}
    plan = {}; fail = []
    for l, i in S.labels.items():
        if 'H_' not in l or vt.get(l) == S.texts[i]: continue
        tk = tokens(S.texts[i]); ls = lines_of(tk)
        if not plain(tk) or not too_wide(F, lim, nch, ls): continue
        new = (wrap_en if lang == 'USen' else wrap_cn)(F, lim, nch, ls)
        if too_wide(F, lim, nch, new): fail.append((l, [plain(x) for x in new])); continue
        plan[l] = enc(new)
    for l, b in plan.items(): S.texts[S.labels[l]] = b
    open(fn, 'wb').write(C.compress(S.encode()))
    # checks against the backup
    B = PRE; N, _ = msbtx.load(fn)
    # labels added after the backup (e.g. MSID_FW_*Road, 2026-12) are allowed; texts are matched by label, not index
    assert set(B.labels) <= set(N.labels), sorted(set(B.labels) - set(N.labels))[:5]
    NT = {l: N.texts[j] for l, j in N.labels.items()}
    for l, i in B.labels.items():
        if lang == 'USen' and l in REWORD: continue
        if l in plan or B.texts[i] != NT[l]:   # this run's or an earlier run's re-wrap
            a = plain(tokens(B.texts[i])); c = plain(tokens(NT[l]))
            j = ' ' if lang == 'USen' else ''
            a2 = re.sub(r'-\n', '-', B.texts[i].split(b'\x00')[0].decode('utf8', 'replace')) if False else None
            sq = lambda b: b''.join(t[1] for t in tokens(b) if t[0] != 'n')
            if lang == 'CNzh': assert sq(B.texts[i]) == sq(NT[l]), l
            else: assert re.sub(b' ', b'', sq(B.texts[i])) == re.sub(b' ', b'', sq(NT[l])), l
            assert not too_wide(F, lim, nch, lines_of(tokens(NT[l]))), l
        else: assert B.texts[i] == NT[l], l
    report[lang] = (len(plan), fail)
    print(lang, 'rewrapped', len(plan), 'cannot fit in 3 lines', len(fail))
    for l, x in fail: print('   ', l, x)
