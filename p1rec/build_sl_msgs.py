"""Solel / Lyrah text, USen + CNzh (owner 2026-12-02). Every entry is cloned from Eishet's entry of the same family
(attribute record copied; her speaker string swapped; facial expression kept when the unit uses it in the story, else
the closest by mood; voice reference fields 14 / 15 set to one of the unit's own short voiced story lines by mood).
Families: skills, scout talk, scout info, gifts, meals, likes, strengths, level-up, class change, roster, arena, temple
service, exploring, camp, failed capture, fast-travel help, bath, theatre (act / watch), perch.
Profile roster fields for Lyrah (Solel keeps the game's own roster texts where they exist). Idempotent."""
import sys, struct, os, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
import msbtx
from sk import SK
import sl_text as X
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
HAPPY = {'ニコ', '喜び', '喜び同意', '歓喜', '期待', '安らぎ', '照れ', '喜び否定'}
SOUR = {'苦痛', '悔恨', '呆れ2', '呆れ', '嫌悪', '焦り', '困り', '落ち込み', '悲しみ', '悲しみ否定', '悲しみ同意', '怒り', '敵意', '苛立ち', '否定', 'ギュッ閉じ', '苦笑い', '深刻'}
def mood(e): return 'h' if e in HAPPY else 's' if e in SOUR else 'n'
def pick_expr(code, e):
    ok = X.EXPR_OK[code]
    if not e or e in ok: return e
    same = [x for x in ok if mood(x) == mood(e)]
    return (same or ['通常'])[0]
log = []; cnt = {}
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
def put(M, lab, txt, like, code, md=None, keep=False):
    """write lab cloned from like (Eishet's entry); keep=True: leave an existing non-empty game text alone"""
    b = (txt + '\x00').encode()
    if lab in M.labels:
        if keep and M.texts[M.labels[lab]].split(b'\0')[0]: return
        M.texts[M.labels[lab]] = b
    else:
        assert like in M.labels, like; M.add(lab, b, like)
    i = M.labels[lab]
    if not M.atr: return
    spk = X.SPK[code]; npos = len(M.atr_pos)
    for n in range(npos):
        v = fget(M, i, n)
        if v == 'イシエト': fset(M, i, n, spk)
    if npos > 6:
        e = fget(M, i, 6) if npos > 6 else ''
        ne = pick_expr(code, e)
        if ne != e: fset(M, i, 6, ne)
        if md is None: md = mood(ne)
    if npos >= 16 and fget(M, i, 3) == spk:
        pool = X.VOX[code][md or 'n']; q = cnt.get((code, md), 0); cnt[(code, md)] = q + 1
        fset(M, i, 14, pool[q % len(pool)]); fset(M, i, 15, pool[q % len(pool)])
def run(fn, items):
    for lang, li in (('USen', 0), ('CNzh', 1)):
        p = G + f'Msg/{lang}/{fn}.msbt.zst'; src = p if os.path.exists(p) else V + f'{lang}/{fn}.msbt.zst'
        M, _ = msbtx.load(src); n0 = len(M.labels)
        for it in items:
            lab, t, like, code = it[:4]; md = it[4] if len(it) > 4 else None; keep = it[5] if len(it) > 5 else False
            put(M, lab, t[li] if isinstance(t, tuple) else t, like, code, md, keep)
        open(p, 'wb').write(C.compress(M.encode())); log.append((lang, fn, len(M.labels) - n0))
run('Skill', [(l, t, 'MSID_H_FW_UCls_Lon' if '_H_' in l else 'MSID_FW_UCls_Lon', 'Sol') for l, t in X.SK_T.items()])
MOODS_LV = {'00': 'h', '01': 'n', '02': 'n'}
for code, d in X.T.items():
    it = []
    for m in ('m01', 'm02', 'm03', 'm04'):
        it.append((f'MID_LGV_Scout_{code}_{m}', '<TH>', f'MID_LGV_Scout_Ish_{m}', code))
        for k, t in d['SCOUT'].items():
            if k.startswith(m): it.append((f'MID_LGV_Scout_{code}_{k}', t, f'MID_LGV_Scout_Ish_{k}', code))
    run('Scout', it)
    run('ScoutInfo', [(f'MID_ScoutInfo_Characteristic_{code}', d['INFO'], 'MID_ScoutInfo_Characteristic_Ish', code)])
    it = []
    for kind, t in d['GIFT'].items():
        b = f'MID_GiftReaction_Gratitude_{kind}_%s_m01'; md = 's' if kind == 'LESS' else 'h'
        it += [(b % code, '<TH>', b % 'Ish', code), (b % code + '_001', t, b % 'Ish' + '_001', code, md)]
    run('GiftReaction', it)
    run('Meal', [(f'MID_SV_Meal_{code}_{k}', t, f'MID_SV_Meal_Ish_{k}', code, 's' if k.startswith('m03') else 'h') for k, t in d['MEAL'].items()])
    run('LikesDislikes', [(f'MID_Likes_{code}_{k}', t, f'MID_Likes_Ish_{k}', code, {'m01': 's', 'm02': 'n'}.get(k, 'h')) for k, t in d['LIKES'].items()] +
                         [(f'MID_Strengths_{code}_{k}', t, f'MID_Strengths_Ish_{k}', code, {'m01': 's', 'm02': 'n'}.get(k, 'h')) for k, t in d['STR'].items()])
    lv = [(pat % code, t, pat % 'Ish', code, 's' if 'Min' in pat else 'h' if 'Max' in pat else 'n') for pat, t in d['LV'].items()]
    run('Classchange', [x for x in lv if x[0].startswith('MID_SV_ClassChange')])
    run('Levelup', [x for x in lv if x[0].startswith(('MID_LevelUp', 'MID_Skill_LevelUp'))])
    r = d['ROSTER']; ro = [(f'MID_Roster_Position_{code}_001', r['Position'], 'MID_Roster_Position_Ish_001', code, None, True),
                           (f'MID_Roster_Hobby_{code}_001', r['Hobby'], 'MID_Roster_Hobby_Ish_001', code, None, True),
                           (f'MID_Roster_Like_{code}_001', r['Like'], 'MID_Roster_Like_Ish_001', code, None, True),
                           (f'MID_Roster_Dislike_{code}_001', r['Dislike'], 'MID_Roster_Dislike_Ish_001', code, None, True)]
    ro += [(f'MID_Roster_Career_{code}_00{q + 1}', t, f'MID_Roster_Career_Ish_00{q + 1}', code, None, q == 0) for q, t in enumerate(r['Career'])]
    run('Roster', ro)
    F = d['FAC']
    run('Arena_Train', [(f'MID_SV_ArenaTrain_{code}_m0{q + 1}_01', t, f'MID_SV_ArenaTrain_Ish_m0{q + 1}_01', code, 'nnhhhs'[q]) for q, t in enumerate(F['Arena_Train'])])
    SV = ['m01_01', 'm01_02', 'm01_03', 'm01_04', 'm01_05', 'm01_06', 'm02_01', 'm03_01', 'm04_01', 'm05_01']
    run('Serve', [(f'MID_SV_Serve_{code}_{k}', t, f'MID_SV_Serve_Ish_{k}', code, 'nhnhsnhnhs'[q]) for q, (k, t) in enumerate(zip(SV, F['Serve']))])
    run('Gmap_Explore', [(f'MID_Gmap_Explore_{k}_{code}_001', t, f'MID_Gmap_Explore_{k}_Ish_001', code, md) for (k, md), t in zip((('BAD', 's'), ('GOOD', 'n'), ('PERFECT', 'h')), F['Gmap_Explore'])])
    run('Gmap_Wait', [(f'MID_Gmap_Fix_Normal_{code}_m0{q + 1}_001', t, f'MID_Gmap_Fix_Normal_Ish_m0{q + 1}_001', code, 'nhnnn'[q]) for q, t in enumerate(F['Gmap_Wait'])])
    run('Gmap_CaptureAnimal', [(f'MID_Gmap_CaptureAnimalFailed_{code}_001', F['Gmap_CaptureAnimal'][0], 'MID_Gmap_CaptureAnimalFailed_Ish_001', code, 's')])
    run('System_Facility', [(f'MID_FT_CharacterHelp_{code}', d['FT'], 'MID_FT_CharacterHelp_Ile', code, None, True)])
    run('Thermae', [(f'MID_SV_Thermae_{code}_{k}', t, f'MID_SV_Thermae_Ish_{k}', code, 'hnnhh'[q]) for q, (k, t) in enumerate(zip(['m01_01', 'm01_02', 'm01_03', 'm02_01', 'm03_01'], d['BATH']))])
    run('Stage_Act', [(f'MID_SV_StageAct_{code}_m0{q + 1}_01', t, f'MID_SV_StageAct_Ish_m0{q + 1}_01', code, 'hhns'[q]) for q, t in enumerate(d['STAGE'])])
    run('Stage_Watch', [(f'MID_SV_StageWatch_{code}_m0{q + 1}_01', t, f'MID_SV_StageWatch_Ish_m0{q + 1}_01', code, 'hns'[q]) for q, t in enumerate(d['STAGE_W'])])
    B = d['BIRD']; bi = []
    for key, suf, md in (('g1', 'm01_01', 'h'), ('g2', 'm01_02', 'h'), ('b1', 'm03_01', 'n'), ('b2', 'm04_01', 'h')):
        bi.append((f'MID_SV_Bird_{code}_{suf}', B[key], f'MID_SV_Bird_Ish_{suf}', code, md))
    for n, q in enumerate(B['q']): bi.append((f'MID_SV_Bird_{code}_m02_{n + 1:02d}', (q[1], q[2]), f'MID_SV_Bird_Ish_m02_{n + 1:02d}', code, 'h'))
    run('Bird', bi)
# ---------------- Profile roster fields (Lyrah; Solel only where the game left them empty), fast-travel help label
Pr = SK(G + 'GameData/Profile.bin'); PF = [f[0] for f in Pr.F]; ix = PF.index
for k, code in (('PRF_ライラー', 'Lyr'), ('PRF_ソレル', 'Sol')):
    def setp(f, v):
        if not Pr.get(k, ix(f)): Pr.sptr(k, ix(f), v)
    setp('肩書', f'MID_Roster_Position_{code}_001'); setp('趣味', f'MID_Roster_Hobby_{code}_001'); setp('好きなもの', f'MID_Roster_Like_{code}_001')
    setp('嫌いなもの', f'MID_Roster_Dislike_{code}_001'); setp('ファストトラベル紹介文', f'MID_FT_CharacterHelp_{code}')
    cur = Pr.get(k, ix('経歴')) or []
    want = [f'MID_Roster_Career_{code}_00{q}' for q in range(1, 6)]
    Pr.strs(k, ix('経歴'), cur + [w for w in want if w not in cur])
Pr.save(G + 'GameData/Profile.bin'); Pr = SK(G + 'GameData/Profile.bin')
for k in ('PRF_ソレル', 'PRF_ライラー'):
    print(k, [(PF[j], Pr.get(k, j)) for j in range(len(PF)) if PF[j] in ('肩書', '経歴', '趣味', '好きなもの', '嫌いなもの', 'ファストトラベル紹介文', 'スカウト紹介文', '施設会話用識別子')])
print(sum(x[2] for x in log), 'entries added;', len(log), 'file writes')
