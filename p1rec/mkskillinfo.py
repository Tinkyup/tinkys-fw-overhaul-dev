"""Owner 2026-12-02/03 (screenshot: Fabio's map unit-detail panel shows 1 personal row and 3 class-ability rows): the
ability panel of the unit-detail screens should show 3 personal rows (1 + 2 extra) and 4 class rows, with tighter row
spacing so it still fits in its window (owner's choice). Code side: skillinfo_rows_code.py (row counts 3 / 4).

Layout Common.arc blyt/Common_Skillinfo.bflyt (vanilla in the mod until now). It is the part L_SkillInfo of
Common_UnitInfoDetail_L (window pic WdwSkillInfo 332x710), used by Battle.arc Battle_UnitInfoDetail and by
Common_UnitInfoScout; no other layout embeds it and no animation moves its panes.
  - alignment pane A_Skill (ali1, vertical, top start, default margin at +0x58): children in order become
    L_Person00, L_Person01*, L_Person02*, Border01, L_Job00, L_Job01, L_Job02, L_Job03*, Border02, L_Equip00..04,
    Border03, L_Ride00 (* = new: copies of L_Person00 / L_Job02 with their own usd1).
  - the game re-runs the alignment at run time (ui2d AlignmentPane: dirty at load, and the fill function 0x15B1D80 calls
    SetDirty 0x56B600 on A_Skill after every fill; vertical layout 0x56C260: first child's top at the pane top
    (height/2), then each visible child goes 'own margin' (ui2dsys flag bit 0 + float) or the pane's default margin
    below the previous one). So the spacing is set through the margins, and every child also gets the explicit y the
    same rule gives (part height 36, border height 4), so the file is consistent with what the game computes.
    Default margin 16 -> 6 (row to row), margins 26 (borders) / 22 (L_Job00, L_Equip00) -> 11, L_Ride00 gets margin 11
    (it used the default 16).
  - help-cursor links (ui2dsys usd1 UpElement / DownElement by pane name) rebuilt: L_Person00 Down L_Person01;
    L_Person01 Up L_Person00 Down L_Person02; L_Person02 Up L_Person01 Down L_Job00; L_Job00 Up L_Person02;
    L_Job02 Down L_Job03; L_Job03 Up L_Job02 Down L_Equip00; L_Equip00 Up L_Job03. Others unchanged.
Works on the mod's CURRENT Common.arc.zst (it already has the Stats-page edits of mklayout.py / mkplayout.py); the
original Skillinfo is taken from the backup p1rec/bak_skillinfo/Common.arc.zst (first run copies the current file there)
and must equal the update's file. The new bflyt is appended to the archive (on a re-run the previously appended copy at
the end is dropped first) and its SFAT entry repointed; every other file is asserted byte-identical. Idempotent."""
import struct, sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude/exefs'); import sarc, bflyt
Z = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Common.arc.zst'
BKD = '/home/claude/p1rec/bak_skillinfo/'; BK = BKD + 'Common.arc.zst'
VAN = '/mnt/user-data/uploads/131072/romfs/Layout/Common.arc.zst'
os.makedirs(BKD, exist_ok=True)
if not os.path.exists(BK): shutil.copy(Z, BK)
NAME = 'blyt/Common_Skillinfo.bflyt'
H_PART, H_BORDER = 36.0, 4.0          # pane heights (part size 492x36, border pic 262x4)
GAP, MARGIN = 6.0, 11.0               # ali1 default margin (row to row) / own margin of borders and first rows
MARGINED = ('Border01', 'Border02', 'Border03', 'L_Job00', 'L_Equip00', 'L_Ride00')
ORDER = ['L_Person00', 'L_Person01', 'L_Person02', 'Border01', 'L_Job00', 'L_Job01', 'L_Job02', 'L_Job03', 'Border02',
         'L_Equip00', 'L_Equip01', 'L_Equip02', 'L_Equip03', 'L_Equip04', 'Border03', 'L_Ride00']
LINKS = {'L_Person00': [('DownElement', 'L_Person01')],
         'L_Person01': [('UpElement', 'L_Person00'), ('DownElement', 'L_Person02')],
         'L_Person02': [('UpElement', 'L_Person01'), ('DownElement', 'L_Job00')],
         'L_Job00': [('UpElement', 'L_Person02'), ('DownElement', 'L_Job01')],
         'L_Job02': [('UpElement', 'L_Job01'), ('DownElement', 'L_Job03')],
         'L_Job03': [('UpElement', 'L_Job02'), ('DownElement', 'L_Equip00')],
         'L_Equip00': [('UpElement', 'L_Job03'), ('DownElement', 'L_Equip01')]}
PANES = ('pan1', 'pic1', 'txt1', 'prt1', 'wnd1', 'bnd1', 'ali1')
def pname(s): return bytes(s[0xc:0x24]).split(b'\0')[0].decode()
def rename(s, n):
    s = bytearray(s); s[0xc:0x24] = n.encode().ljust(24, b'\0'); return s
# ---- usd1 (extended user data): u32 count, entries (nameOff u32, dataOff u32 (both from the entry), count u16, type u8,
# pad u8); per entry its data then its name; type 0 = string (count = length), type 3 = ui2d system data (20 bytes here)
def usd_parse(s):
    n = struct.unpack_from('<I', s, 8)[0]; out = []
    for i in range(n):
        e = 0xc + 12 * i; no, do, cnt, ty, pad = struct.unpack_from('<IIHBB', s, e)
        name = bytes(s[e + no:s.index(b'\0', e + no)]).decode()
        if ty == 0: val = bytes(s[e + do:e + do + cnt]).decode(); assert s[e + do + cnt] == 0
        elif ty == 3: val = bytes(s[e + do:e + no]); assert cnt == 1 and len(val) == 20, (name, cnt, len(val))
        else: raise ValueError('usd1 type %d' % ty)
        out.append((name, ty, val))
    return out
def usd_build(ents):
    n = len(ents); tab = bytearray(); body = bytearray(); base = 0xc + 12 * n
    for i, (name, ty, val) in enumerate(ents):
        e = 0xc + 12 * i
        if ty == 3: assert (base + len(body)) % 4 == 0; do = base + len(body) - e; body += val; cnt = 1
        else: do = base + len(body) - e; body += val.encode() + b'\0'; cnt = len(val.encode())
        no = base + len(body) - e; body += name.encode() + b'\0'
        tab += struct.pack('<IIHBB', no, do, cnt, ty, 0)
    s = bytearray(b'usd1') + struct.pack('<II', 0, n) + tab + body
    while len(s) % 4: s.append(0)
    struct.pack_into('<I', s, 4, len(s)); return s
def sysdata(raw, margin):
    raw = bytearray(raw); assert raw[:12] == bytes.fromhex('000001000800000002000000'), raw.hex()
    if margin is None: raw[12:20] = bytes(8)
    else: raw[12:20] = struct.pack('<If', 1, margin)
    return bytes(raw)
def layout(heights, margins, top, gap):
    """ui2d vertical alignment (0x56C260), top start: returns the centre y of each child (y-centred origins)."""
    ys = []; cur = top
    for i, (h, m) in enumerate(zip(heights, margins)):
        if i: cur -= (gap if m is None else m)
        ys.append(cur - h / 2); cur -= h
    return ys, cur
def patch(b):
    hl = struct.unpack_from('<H', b, 6)[0]; S = [bytearray(b[p:p + sz]) for m, p, sz in bflyt.sections(b)]
    assert b[:4] == b'FLYT' and hl + sum(len(s) for s in S) == len(b)
    for s in S:
        if s[:4] == b'usd1': assert usd_build(usd_parse(s)) == s, 'usd1 serializer does not round-trip'
    mg = [bytes(s[:4]).decode() for s in S]
    ia = next(i for i, s in enumerate(S) if mg[i] == 'ali1' and pname(s) == 'A_Skill')
    assert mg[ia + 1] == 'pas1'
    ch = {}; k = ia + 2                                    # children of A_Skill: pane + its usd1
    while mg[k] != 'pae1':
        assert mg[k] in PANES and mg[k + 1] == 'usd1', (k, mg[k]); ch[pname(S[k])] = (S[k], S[k + 1]); k += 2
    end = k
    assert list(ch) == [n for n in ORDER if n not in ('L_Person01', 'L_Person02', 'L_Job03')], list(ch)
    ch['L_Person01'] = (rename(ch['L_Person00'][0], 'L_Person01'), ch['L_Person00'][1])
    ch['L_Person02'] = (rename(ch['L_Person00'][0], 'L_Person02'), ch['L_Person00'][1])
    ch['L_Job03'] = (rename(ch['L_Job02'][0], 'L_Job03'), ch['L_Job02'][1])
    heights, margins = [], []
    for n in ORDER:
        p = ch[n][0]; w, h = struct.unpack_from('<ff', p, 0x4c)
        assert (p[9] >> 2) & 3 == 0 and p[8] & 1, (n, p[9], p[8])     # y-centred origin, visible
        assert h == (H_PART if p[:4] == b'prt1' else H_BORDER), (n, h)
        heights.append(h); margins.append(MARGIN if n in MARGINED else None)
    ali = bytearray(S[ia]); ah = struct.unpack_from('<f', ali, 0x50)[0]
    assert struct.unpack_from('<I', ali, 0x54)[0] == 0 and ali[0x5d] == 1 and ali[0x5c] == 0   # top start, vertical, no edge stretch
    assert struct.unpack_from('<f', ali, 0x58)[0] in (16.0, GAP)
    struct.pack_into('<f', ali, 0x58, GAP)
    ys, bottom = layout(heights, margins, ah / 2, GAP)
    body = []
    for n, y, m in zip(ORDER, ys, margins):
        p, u = ch[n]; p = bytearray(p); struct.pack_into('<f', p, 0x30, y)
        ents = usd_parse(u); assert ents[0][0] == 'ui2dsys' and ents[0][1] == 3
        new = [('ui2dsys', 3, sysdata(ents[0][2], m))]
        new += [(k2, 0, v) for k2, v in LINKS[n]] if n in LINKS else [e for e in ents[1:]]
        body += [p, usd_build(new)]
    S2 = S[:ia] + [ali] + S[ia + 1:ia + 2] + body + S[end:]
    out = bytearray(b[:hl]) + b''.join(S2)
    struct.pack_into('<I', out, 0xc, len(out)); struct.pack_into('<H', out, 0x10, len(S2))
    return bytes(out), dict(zip(ORDER, ys)), bottom
D = zstandard.ZstdDecompressor()
def arcfiles(d):
    e, _, _ = sarc.parse(bytes(d)); return {x[0]: bytes(d[x[2]:x[3]]) for x in e}
bk = D.decompress(open(BK, 'rb').read(), max_output_size=500_000_000)
orig_sk = arcfiles(bk)[NAME]
assert orig_sk == arcfiles(D.decompress(open(VAN, 'rb').read(), max_output_size=500_000_000))[NAME], 'backup Skillinfo is not the update file'
nb, Y, bottom = patch(orig_sk)
d = bytearray(D.decompress(open(Z, 'rb').read(), max_output_size=500_000_000)); before = arcfiles(d)
ents, doff, mult = sarc.parse(bytes(d))
idx = next(k for k, e in enumerate(ents) if e[0] == NAME); n_, h, s, e = ents[idx]
other_end = max(x[3] for x in ents if x[0] != NAME)
if s >= other_end:                      # our copy from an earlier run sits at the end: drop it
    del d[other_end:]
else:
    assert before[NAME] == orig_sk, 'current Skillinfo is neither the original nor our appended copy'
while len(d) % 0x100: d.append(0)
ns = len(d); d += nb
while len(d) % 0x10: d.append(0)
hl = struct.unpack_from('<H', d, 4)[0]; ent = hl + 12 + 16 * idx
assert struct.unpack_from('<I', d, ent)[0] == h
struct.pack_into('<II', d, ent + 8, ns - doff, ns - doff + len(nb)); struct.pack_into('<I', d, 8, len(d))
after = arcfiles(d)
assert after[NAME] == nb and set(after) == set(before)
assert all(after[k] == before[k] for k in before if k != NAME), 'another file changed'
bkf = arcfiles(bk)
print('other files identical to the backup:', all(after[k] == bkf[k] for k in bkf if k != NAME), len(after) - 1)
OUT = os.environ.get('SKILLINFO_OUT', Z)      # dry run: write elsewhere
open(OUT, 'wb').write(zstandard.ZstdCompressor(level=19).compress(bytes(d)))
# ---- read back from disk
chk = arcfiles(D.decompress(open(OUT, 'rb').read(), max_output_size=500_000_000))
assert chk[NAME] == nb and all(chk[k] == before[k] for k in before if k != NAME)
b = chk[NAME]; secs = bflyt.sections(b)
print('bflyt %d bytes, %d sections (was %d bytes, %d)' % (len(b), len(secs), len(orig_sk), len(bflyt.sections(orig_sk))))
last = None
for m, p, sz in secs:
    if m == 'ali1': print('ali1 %s default margin %g' % (pname(b[p:p + sz]), struct.unpack_from('<f', b, p + 0x58)[0]))
    if m in PANES: last = (m, pname(b[p:p + sz]), struct.unpack_from('<f', b, p + 0x30)[0], struct.unpack_from('<f', b, p + 0x50)[0])
    if m == 'usd1' and last and last[1] in ORDER:
        u = usd_parse(b[p:p + sz]); fl, mgn = struct.unpack_from('<If', u[0][2], 12)
        print('  %-10s y %7.1f h %2g  margin %-4s %s' % (last[1], last[2], last[3], mgn if fl & 1 else '-', [(x[0], x[2]) for x in u[1:]]))
WIN_H, OFF = 710.0, -48.0 - 56.0 - 2.0    # WdwSkillInfo height; L_SkillInfo + N_Skill + A_Skill y
print('last row bottom %.1f in A_Skill = %.1f in the window (window bottom -%g, %.1f left)' % (bottom, OFF + bottom, WIN_H, WIN_H + OFF + bottom))
