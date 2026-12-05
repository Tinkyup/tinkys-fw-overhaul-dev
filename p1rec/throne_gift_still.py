"""Kalla / Mars gift reactions: no standing gesture at the talk start (owner 2026-12-05: Kalla stands on her throne after a
gift / new bond; owner's idea: the mod-made gift lines give her a standing motion). hubfill (run_gods.py) cloned these
8 entries' attributes from other units' gift lines, so each starts with 拠点_会話開始(アクセス先, , Emo...) (EmoLaughLow,
EmoTouchNeck, EmoFistPumpHigh, EmoConfident). The base game's entries for Car / Mar are empty placeholders. New value:
拠点_会話開始(アクセス先, ) - the base game's own no-motion form (LG_1SEO_c06 MID_LGV_1SEO_c06_B04_m01_001).
Run after p1rec/hubfill/run_gods.py. Backups: p1rec/bak_thronegift/<lang>_GiftReaction.msbt.zst (rebuilt from them on every run)."""
import sys, os, re, struct, shutil, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; B = '/home/claude/p1rec/bak_thronegift/'
NEW = '拠点_会話開始(アクセス先, )'
LABS = ['MID_GiftReaction_Gratitude_%s_%s_m01_001' % (k, c) for c in ('Car', 'Mar') for k in ('BIRTHDAY', 'LESS', 'MORE', 'NORMAL')]
def fields(M, i):
    t = bytes(M.atr_tail); out = []
    for k in M.atr_pos:
        o = struct.unpack_from('<I', M.atr_recs[i], k)[0] - M._ob; out.append(t[o:t.find(b'\0', o)].decode('utf8') if 0 <= o < len(t) else None)
    return out
for lang in ('USen', 'CNzh'):
    p = G + lang + '/GiftReaction.msbt.zst'; bk = B + lang + '_GiftReaction.msbt.zst'
    if not os.path.exists(bk): shutil.copy(p, bk)
    M, _ = msbtx.load(bk); ch = 0
    for l in LABS:
        i = M.labels[l]; f = fields(M, i)
        hit = [k for k, v in enumerate(f) if v and v.startswith('拠点_会話開始(')]; assert len(hit) == 1, (lang, l, f)
        assert re.fullmatch(r'拠点_会話開始\(アクセス先, , ?\s*Emo\w+\s*\)', f[hit[0]]), f[hit[0]]
        off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + NEW.encode() + b'\x00'
        struct.pack_into('<I', M.atr_recs[i], M.atr_pos[hit[0]], off); ch += 1
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    A, _ = msbtx.load(bk); N, _ = msbtx.load(p); diff = []
    assert sorted(A.labels) == sorted(N.labels)
    for l in A.labels:
        a, n = A.labels[l], N.labels[l]
        assert bytes(A.texts[a]) == bytes(N.texts[n]), l
        fa, fn = fields(A, a), fields(N, n)
        assert bytes(A.atr_recs[a])[:0] == b'' and len(A.atr_recs[a]) == len(N.atr_recs[n])
        for k, (x, y) in enumerate(zip(fa, fn)):
            if x != y: diff.append((l, k, x, y))
        ra, rn = bytearray(A.atr_recs[a]), bytearray(N.atr_recs[n])
        for k in A.atr_pos: ra[k:k + 4] = rn[k:k + 4] = b'\0\0\0\0'
        assert ra == rn, l
    assert len(diff) == 8 and {d[0] for d in diff} == set(LABS) and all(d[3] == NEW for d in diff), diff
    print(lang, 'changed', ch, 'labels', len(N.labels)); [print('  ', d[0], repr(d[2]), '->', d[3]) for d in diff]
