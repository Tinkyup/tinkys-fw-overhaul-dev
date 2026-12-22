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
line breaks removed their text equals the backup's.

Correction (2026-12-22): the limits above were wrong. The game's scale is font size / font metric per axis (width 22.05 /
49 = 0.45, height 31.5 / 70 = 0.45; exefs main.mem 0x193eca0, the fit function every text box goes through), not 22 / 70.
Boxes that show help text: Common_InfoTxt 368 wide = 817 units (X help window), its 434 override in Common_InfoTitle = 964
units, Common_UnitInfoStatus T_Help 346 = 768 units. The function narrows all letters of the text by box / widest line, never
below 0.745 (0x21b5a00; AutoFitLower overrides it). The game's own help keeps to 768 units in Chinese and 962 in English
(so its English is already narrowed in the 817 box). Limits are now EN 961 and CN 768 (817 when 768 needs a 4th line);
value tags count as the number they print and plural tags as their longest form.
Arguments: [Mods/romfs folder] [--backup folder]; FW_FONTS / FW_VMSG select the font and vanilla Msg folders."""
import sys, os, re, shutil, struct, zstandard
_R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if '__file__' in globals() else '/home/claude'
sys.path[:0] = [_R, _R + '/p1rec/fontw']
import msbtx
from ffnt import Font
ARGS = sys.argv[1:] if __name__ == '__main__' else []
BK = '/home/claude/p1rec/bak_helpwrap/'
if '--backup' in ARGS: k = ARGS.index('--backup'); BK = os.path.join(ARGS[k + 1], ''); del ARGS[k:k + 2]
M = os.path.join(ARGS[0] if ARGS else '/home/claude/out143/04007EF01F8AE000/Mods/romfs', 'Msg', ''); V = '/home/claude/gd/x/'
FD = os.path.join(os.environ.get('FW_FONTS', "/mnt/c/Switch/Fire Emblem Fortune's Weave/base/romfs/Font"), '')
os.makedirs(BK, exist_ok=True)
EXT = Font(FD + '__System_Ext.bffnt.zst')
CFG = {'USen': (Font(FD + '__System.bffnt.zst'), 961, 55), 'CNzh': (Font(FD + '__System_CNzh.bffnt.zst'), 768, 24)}
CN_WIDE = 817
VMSG = os.path.join(os.environ.get('FW_VMSG', '/mnt/user-data/uploads/131072/romfs/Msg'), '')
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
def shown(tk):   # plain text with each tag as the text it prints: a number (signed right after a stat name), the longest plural form
    out = ''
    for k, b in tk:
        if k == 'c': out += b.decode(); continue
        if k != 't' or b[0] != 0xE: continue
        g, t, n = struct.unpack_from('<HHH', b, 1); d = b[7:7 + n]
        if g == 1: out += '+00' if out[-1:].isalpha() else '00'
        elif g in (4, 5):
            i = 2; forms = []
            while i + 2 <= n: L = struct.unpack_from('<H', d, i)[0]; forms.append(d[i + 2:i + 2 + L].decode()); i += 2 + L
            out += max(forms, key=len, default='')
    return out
def width(F, tk): return F.measure(shown(tk), EXT)[0]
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
def wrap_cn(F, lim, nch, ls, dense=False):   # dense: fill every line instead of keeping clauses whole
    flat = [t for l in ls for t in l]; clauses = [[]]
    for k, t in enumerate(flat):   # a clause ends after PREF punctuation (closing punctuation that follows stays with it)
        clauses[-1].append(t)
        nxt = flat[k + 1][1].decode() if k + 1 < len(flat) and flat[k + 1][0] == 'c' else ''
        if t[0] == 'c' and t[1].decode() in PREF and nxt not in CLOSE: clauses.append([])
    clauses = [flat] if dense else [c for c in clauses if c]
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
def tries(lang, F, lim, nch, ls):   # the first layout that fits, best first
    if lang == 'USen': yield lim, wrap_en(F, lim, nch, ls); return
    yield lim, wrap_cn(F, lim, nch, ls); yield lim, wrap_cn(F, lim, nch, ls, True)
    yield CN_WIDE, wrap_cn(F, CN_WIDE, nch, ls); yield CN_WIDE, wrap_cn(F, CN_WIDE, nch, ls, True)
def squash(b): return b''.join(t[1] for t in tokens(b) if t[0] != 'n').replace(b' ', b'')
report = {}
for lang, (F, lim, nch) in CFG.items():
    for name in ('Skill', 'Item'):
        fn = M + lang + '/' + name + '.msbt.zst'; bk = BK + lang + '_' + name + '.msbt.zst'
        if not os.path.exists(bk): shutil.copy(fn, bk)
        S, _ = msbtx.load(fn); old = list(S.texts); plan = {}; fail = []
        for l, i in S.labels.items():
            if not re.match(r'M[SI]ID_H_', l): continue
            tk = tokens(old[i]); ls = lines_of(tk)
            if not plain(tk) or not too_wide(F, lim, nch, ls): continue
            if lang == 'CNzh' and not too_wide(F, CN_WIDE, nch, ls) and all(too_wide(F, lim, nch, x) for w, x in tries(lang, F, lim, nch, ls) if w == lim): continue   # already at the wide limit
            for w, new in tries(lang, F, lim, nch, ls):
                if not too_wide(F, w, nch, new): plan[l] = enc(new); break
            else: fail.append((l, [shown(x) for x in new]))
        for l, b in plan.items():
            assert squash(old[S.labels[l]]) == squash(b), l; S.texts[S.labels[l]] = b
        if plan:
            data = C.compress(S.encode()); open(fn, 'wb').write(data)
            N, _ = msbtx.load(fn); assert N.labels == S.labels and N.texts == S.texts
            assert all(a == b for i, (a, b) in enumerate(zip(old, N.texts)) if i not in {S.labels[l] for l in plan})
            if lang == 'USen' and os.path.exists(M + 'EUen'):   # UK text = US text
                U, _ = msbtx.load(M + 'EUen/' + name + '.msbt.zst'); assert U.labels == S.labels and U.texts == old, 'EUen differs'
                open(M + 'EUen/' + name + '.msbt.zst', 'wb').write(data)
        report[lang, name] = (len(plan), fail)
        print(lang, name, 'rewrapped', len(plan), 'need shorter wording', len(fail))
if os.environ.get('FW_FAILS'):
    import json; json.dump({' '.join(k): v[1] for k, v in report.items()}, open(os.environ['FW_FAILS'], 'w'), ensure_ascii=False, indent=0)
