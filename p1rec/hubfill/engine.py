"""Hub / facility text filler. D[file][label] = (en, cn). For every label: the entry is created (cloned) or, when it
exists, its attribute record is replaced by a clone of a donor entry of the same template (same line of another unit),
because the game's own Cleobulus / Myson entries are dummied out (text of NULs, no speaker, no motion). Then the speaker
is swapped, voice references are cleared, and a reaction clip (PartVoice) is chosen by mood among the clips the unit has."""
import sys, struct, re, os, json, zstandard, textwrap
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
SPK = {'Fot': 'フォトナ', 'Cas': 'カストール', 'Mna': 'マーナ', 'Lon': 'ロン', 'Ish': 'イシエト', 'Gan': 'ガンシン', 'Gil': 'ギルキルス', 'Lec': 'レヒネル', 'Shi': 'シンラ',
       'Cir': 'チルネシュ', 'Che': 'チェイエン', 'Cle': 'クレオブロス', 'Mys': 'ミュソン', 'Hyo': 'ヒョウシ', 'Day': 'ダヤン', 'Orp': 'オルフェウス'}
src = open('/home/claude/p1rec/facility_voice.py', encoding='utf8').read()
PTV = re.search(r"^PTV = '([^']+)'", src, re.M).group(1).split()
PV = json.load(open('/home/claude/work155/partvoice.json'))
WANT = {'h': ['Delight', 'Laughter', 'Praise', 'Gratitude', 'GreatGratitude', 'Positive', 'Yes', 'Resolve', 'Amaze', 'Suggestion'],
        'n': ['Thought1', 'Reply', 'Thought2', 'Yes', 'Positive', 'Suggestion', 'Resolve'],
        's': ['Apathy', 'Sorrow', 'Bewilderment', 'Negative', 'No', 'Despair', 'Contempt', 'Angry', 'Furious', 'Thought2']}
def mood(l):
    m = re.search(r'_(m0\d)(?:_|$)', l); m = m.group(1) if m else ''
    if 'Thermae' in l: return 'h' if re.search(r'_m01_01$|_m02_', l) else 'n'
    if 'StageAct' in l: return {'m01': 'h', 'm02': 'h', 'm03': 'n', 'm04': 's'}[m]
    if 'StageWatch' in l: return {'m01': 'h', 'm02': 'n', 'm03': 's'}[m]
    if 'Likes_' in l or 'Strengths_' in l: return {'m01': 's', 'm02': 'n', 'm03': 'h', 'm04': 'h'}[m]
    if 'SV_Meal' in l: return {'m01': 'h', 'm02': 'n', 'm03': 's'}[m]
    if 'GiftReaction' in l: return 'h' if re.search('MORE|BIRTHDAY', l) else 's' if 'LESS' in l else 'n'
    if 'ArenaTrain' in l: return {'m01': 'n', 'm02': 'n', 'm03': 'h', 'm04': 'h', 'm05': 'h', 'm06': 's'}[m]
    if 'SV_Serve' in l: return 's' if re.search(r'_m01_05$|_m05_', l) else 'h' if re.search(r'_m01_0[24]$|_m02_|_m04_', l) else 'n'
    if 'Explore' in l: return 's' if 'BAD' in l else 'h' if 'PERFECT' in l else 'n'
    if 'CaptureAnimalFailed' in l or 'LevelUp_Min' in l or re.search(r'Condition0[156]', l): return 's'
    if 'LevelUp' in l: return 'h'
    return 'n'
def wrap(t, li):
    if '\n' in t or t.startswith('<'): return t
    if li == 0:
        return '\n'.join(textwrap.wrap(t, 52, break_long_words=False)) if len(t) > 52 else t
    if len(t) <= 20: return t
    best = None
    for k, ch in enumerate(t[:-1]):
        if ch in '，。！？…、；' and t[k + 1] not in '，。！？…、；”':
            a, b = k + 1, len(t) - k - 1
            if best is None or abs(a - b) < abs(best - (len(t) - best)): best = a
    if best is None: best = len(t) // 2
    return t[:best] + '\n' + t[best:]
def code_of(l):
    m = re.search(r'_(' + '|'.join(SPK) + r')\d?(?=_|$)', l); return m.group(1)
def run(D, donors=('Gil', 'Tro', 'Lon', 'Cas'), plain=('Roster', 'ScoutInfo', 'System_Facility')):
    n = 0; rep = {}
    for lang, li in (('USen', 0), ('CNzh', 1)):
        for fn, rows in D.items():
            p = G + f'{lang}/{fn}.msbt.zst'; srcp = p if os.path.exists(p) else V + f'{lang}/{fn}.msbt.zst'
            M, _ = msbtx.load(srcp); cnt = {}
            def fget(i, k):
                o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[k])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
            def fset(i, k, val):
                off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[k], off)
            for lab in sorted(rows):
                t = rows[lab]; code = code_of(lab); b = (wrap(t[li], li) + '\x00').encode()
                if fn in plain or not M.atr:
                    if lab in M.labels: M.texts[M.labels[lab]] = b
                    else:
                        like = next(l for l in M.labels if re.sub(r'_[A-Z][a-z]{2}\d?(?=_|$)', '_X', l) == re.sub(r'_[A-Z][a-z]{2}\d?(?=_|$)', '_X', lab))
                        M.add(lab, b, like)
                    n += 1; continue
                like = None; ns = not t[0].startswith('<TH>')
                if re.search(r'_m\d\d_00[3-9]$', lab) and lab[:-1] + '2' in M.labels and fget(M.labels[lab[:-1] + '2'], 3) == SPK[code]: like = lab[:-1] + '2'
                for dn in (donors if like is None else ()):
                    for cand in (re.sub(r'_' + code + r'(\d?)(?=_|$)', '_' + dn + r'\1', lab), re.sub(r'_' + code + r'\d?(?=_|$)', '_' + dn + '0', lab), re.sub(r'_' + code + r'\d?(?=_|$)', '_' + dn, lab)):
                        if cand in M.labels and cand != lab and M.texts[M.labels[cand]].strip(b'\0 \n') and (fget(M.labels[cand], 3) or not ns): like = cand; break
                    if like: break
                if like is None:                          # same template, any unit; then (extra sub-lines) the _002 / _001 line of this unit
                    tm = re.sub(r'_[A-Z][a-z]{2}\d?(?=_|$)', '_X', lab)
                    for l2 in sorted(M.labels):
                        if l2 != lab and re.sub(r'_[A-Z][a-z]{2}\d?(?=_|$)', '_X', l2) == tm and M.texts[M.labels[l2]].strip(b'\0 \n') and (fget(M.labels[l2], 3) or not ns): like = l2; break
                if like is None and re.search(r'_00\d$', lab):
                    for alt in (lab[:-1] + '2', lab[:-1] + '1'):
                        if alt in M.labels and alt != lab and fget(M.labels[alt], 3) == SPK[code]: like = alt; break
                assert like, (fn, lab)
                dspk = fget(M.labels[like], 3)
                if lab in M.labels:
                    i = M.labels[lab]; M.texts[i] = b; M.atr_recs[i] = bytearray(M.atr_recs[M.labels[like]])
                else:
                    M.add(lab, b, like); i = M.labels[lab]
                is_text = not t[li].startswith('<TH>')
                for k in range(len(M.atr_pos)):
                    v = fget(i, k)
                    if v == dspk and dspk: fset(i, k, SPK[code])
                    elif v.startswith('MID_'): fset(i, k, '')
                if len(M.atr_recs[i]) > 53:
                    pv = 0
                    if is_text and not t[li].startswith('<BLN>'):
                        md = mood(lab); have = PV.get(SPK[code]) or []
                        o = [x for x in WANT[md] if x in have]
                        if o: q = cnt.get((code, md), 0); cnt[(code, md)] = q + 1; pv = PTV.index(o[q % len(o)])
                    M.atr_recs[i][53] = pv
                rep[(fn, like.split('_')[1] if False else re.sub(r'.*_([A-Z][a-z]{2})\d?(?:_.*|$)', r'\1', like))] = rep.get((fn, re.sub(r'.*_([A-Z][a-z]{2})\d?(?:_.*|$)', r'\1', like)), 0) + 1
                n += 1
            open(p, 'wb').write(C.compress(M.encode()))
    print('entries written', n // 2, 'per language; donors', sorted(rep.items()))
