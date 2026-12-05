"""Kalla / Mars / Credna (Cla, added 2026-12-05: he stood up after a gift / recruit at his audience): no standing gesture while they sit on their thrones, the gestures kept where they stand (owner 2026-12-05).
Every Part 1 row of theirs that offers a talk (monthly / gift / recruit) is the throne row 玉座カーラ / 玉座マーズ (IdleSitLoop);
their Part 3 rows (Dagsion free roam, temple ISM_A1x0_3部) stand. hubfill/run_gods.py gave their gift lines (the base game's are
empty placeholders) and the mod's scout lines start with standing gestures, 拠点_会話開始(アクセス先, , Emo...).
Base game pattern used: a line in two versions with message conditions, played by whichever holds (GiftReaction
MID_GiftReaction_Gratitude_MORE_Bon_m01_001 [!セオドラ篇, !3部] / _002 [セオドラ篇, 3部]; condition slots = attribute strings 0-2).
- GiftReaction (12 per language): _001 gets condition !3部 and 拠点_会話開始(アクセス先, ) (the base game's no-motion form,
  LG_1SEO_c06 MID_LGV_1SEO_c06_B04_m01_001); new _002 = the original line (same text and attributes) with condition 3部.
- Scout (MID_LGV_Scout_Car / Mar / Cla_m01..m04): each block _001.._00n becomes the !3部 version (first line 拠点_会話開始(アクセス先, ),
  talk-start commands on later lines removed); new _00(n+1).._00(2n) = the original lines with condition 3部.
Backups p1rec/bak_thronegift/<lang>_<file>.msbt.zst (GiftReaction ones made by the earlier throne_gift_still.py, taken before it
ran); rebuilt from them on every run. Run after hubfill/run_gods.py and the scout builders."""
import sys, os, re, struct, shutil, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; B = '/home/claude/p1rec/bak_thronegift/'
NOMO = '拠点_会話開始(アクセス先, )'; TS = re.compile(r'拠点_会話開始\(アクセス先, ,[\s　]*\w+\s*\)')
def fget(M, i, k):
    t = bytes(M.atr_tail); o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[k])[0] - M._ob
    return t[o:t.find(b'\0', o)].decode('utf8') if 0 <= o < len(t) else None
def fset(M, i, k, v):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + v.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[k], off)
def nf(M, i): return [fget(M, i, k) for k in range(len(M.atr_pos))]
def blocks(M, fn):
    if fn == 'GiftReaction':
        return [['MID_GiftReaction_Gratitude_%s_%s_m01_001' % (k, c)] for c in ('Car', 'Mar', 'Cla') for k in ('BIRTHDAY', 'LESS', 'MORE', 'NORMAL')]
    out = []
    for c in ('Car', 'Mar', 'Cla'):
        for m in ('m01', 'm02', 'm03', 'm04'):
            b = []; n = 1
            while 'MID_LGV_Scout_%s_%s_%03d' % (c, m, n) in M.labels: b.append('MID_LGV_Scout_%s_%s_%03d' % (c, m, n)); n += 1
            assert b, (c, m); out.append(b)
    return out
for fn in ('GiftReaction', 'Scout'):
    for lang in ('USen', 'CNzh'):
        p = G + lang + '/' + fn + '.msbt.zst'; bk = B + lang + '_' + fn + '.msbt.zst'
        if not os.path.exists(bk): shutil.copy(p, bk)
        M, _ = msbtx.load(bk); A, _ = msbtx.load(bk); new = []; exp = {}
        for b in blocks(M, fn):
            n = len(b); base = b[0][:-3]
            for j, l in enumerate(b):
                i = M.labels[l]; f = nf(M, i)
                assert f[0] == f[1] == f[2] == '', (lang, l, f[:3])            # no condition yet
                ts = [k for k, v in enumerate(f) if v and TS.fullmatch(v)]; assert len(ts) <= 1, f
                if fn == 'GiftReaction': assert ts, l
                if j == 0: assert ts, l
                nl = '%s%03d' % (base, n + j + 1); assert nl not in M.labels, nl
                M.add(nl, bytes(M.texts[i]), l); fset(M, M.labels[nl], 0, '3部'); new.append(nl)
                exp[nl] = (l, {0: '3部'})
                fset(M, i, 0, '!3部'); ch = {0: '!3部'}
                if ts:
                    v = NOMO if j == 0 else ''
                    fset(M, i, ts[0], v); ch[ts[0]] = v
                exp[l] = (l, ch)
        open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
        N, _ = msbtx.load(p)
        assert set(N.labels) == set(A.labels) | set(new)
        for l in N.labels:
            src, ch = exp.get(l, (l, {}))
            a, n = A.labels[src], N.labels[l]
            assert bytes(A.texts[a]) == bytes(N.texts[n]), l
            fa, fb = nf(A, a), nf(N, n)
            for k in range(len(fa)): assert fb[k] == ch.get(k, fa[k]), (l, k, fa[k], fb[k])
            ra, rb = bytearray(A.atr_recs[a]), bytearray(N.atr_recs[n])
            for k in A.atr_pos: ra[k:k + 4] = rb[k:k + 4] = b'\0\0\0\0'
            assert ra == rb, l
        print(lang, fn, 'lines changed', len(new), 'added', len(new), 'labels', len(A.labels), '->', len(N.labels))
