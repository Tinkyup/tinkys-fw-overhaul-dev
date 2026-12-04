"""Owner 2026-12-04: at the perch in Part 3, when Eshmel observes the added units as a bird, they don't animate, only the lips move.
Found (Msg/<lang>/Bird.msbt, attribute records of 74 bytes + AOCM byte per entry): every real line of the game has
attribute byte 69 = 1 and AOCM = 255 (803 lines; one more differs only in byte 60). Only the game's 8 unused blank
placeholders (Cleobulus / Myson m01_01, m01_02, m03_01, m04_01) have byte 69 = 2 and AOCM = 254. bird_build.py made the
new lines of 28 units by copying the placeholder MID_SV_Bird_Cle_m01_01 (and filled the 8 placeholders), so 384 lines
per language carry 2 / 254; the 7 units built from their own game greeting (Maxim, Centurio, Hong Hua, Nathan, Troy,
Aswan, Hrih) have 1 / 255. What byte 69 and AOCM mean is not traced in code; the pairing with "only the mouth moves" is
inferred from this pattern.
This script: in USen and CNzh Bird.msbt, every MID_SV_Bird_ line with byte 69 = 2 / AOCM = 254 that has text gets 1 / 255.
In place, idempotent; backups p1rec/bak_birdattr/ (first run). Checks against the backup: same labels and texts, only
those two values changed, and afterwards no line with text keeps 2 / 254."""
import sys, os, shutil, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
BK = '/home/claude/p1rec/bak_birdattr/'; os.makedirs(BK, exist_ok=True)
C = zstandard.ZstdCompressor(level=19)
for lang in ('USen', 'CNzh'):
    p = R + lang + '/Bird.msbt.zst'; b = BK + lang + '_Bird.msbt.zst'
    if not os.path.exists(b): shutil.copy(p, b)
    M, _ = msbtx.load(p); assert M.atr_es == 74 and M.aocm is not None
    n = 0
    for l, i in M.labels.items():
        if not l.startswith('MID_SV_Bird_') or not M.texts[i].split(b'\0')[0]: continue
        r = M.atr_recs[i]
        if r[69] == 2 and M.aocm[i] == 254: r[69] = 1; M.aocm[i] = 255; n += 1
        assert (r[69], M.aocm[i]) == (1, 255), (lang, l, r[69], M.aocm[i])
    blob = C.compress(M.encode())
    if n: open(p, 'wb').write(blob)
    A, _ = msbtx.load(b); B2, _ = msbtx.load(p)
    assert A.labels == B2.labels and A.texts == B2.texts and A.atr_tail == B2.atr_tail and A.tsy == B2.tsy
    ch = 0
    for i in range(len(A.texts)):
        x, y = A.atr_recs[i], B2.atr_recs[i]
        if x != y or A.aocm[i] != B2.aocm[i]:
            assert x[:69] == y[:69] and x[70:] == y[70:] and (x[69], A.aocm[i], y[69], B2.aocm[i]) == (2, 254, 1, 255); ch += 1
    print(lang, 'lines changed this run', n, 'changed vs backup', ch)
