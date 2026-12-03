"""Monthly camp chats of the added units (hub29/d_*.py): D[code]['p_mm'] = (bubble_en, bubble_cn, [(en, cn, expr), ...]).
Each chat is rebuilt from scratch in LG_p_Mmm (USen + CNzh): the unit's old mod entries are deleted, new entries are
cloned from a vanilla chat of the same file, all attribute strings cleared, then set:
  field 3 speaker, field 6 portrait (expression), field 7 motion (first line), byte 53 PartVoice reaction clip, or
  fields 14 / 15 a reference to one of the unit's own voiced lines (units without reaction clips).
Chats that hold a vanilla line or a word-for-word voiced story line are left alone (reported)."""
import sys, os, re, glob, json, struct, textwrap, collections, importlib, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/p1rec/hub29'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
BAK = '/home/claude/p1rec/bak_hub29/'
C = zstandard.ZstdCompressor(level=19)
SPK = {'Fot': 'フォトナ', 'Lon': 'ロン', 'Ish': 'イシエト', 'Gan': 'ガンシン', 'Gil': 'ギルキルス', 'Lec': 'レヒネル', 'Shi': 'シンラ',
       'Cir': 'チルネシュ', 'Che': 'チェイエン', 'Cle': 'クレオブロス', 'Mys': 'ミュソン', 'Hyo': 'ヒョウシ', 'Day': 'ダヤン', 'Orp': 'オルフェウス',
       'Mar': 'マーズ', 'Smi': 'スミルノス', 'Cla': 'クレール', 'Jun': 'ジュラ', 'Car': 'カーラ', 'Aur': 'アウロラ', 'Kou': 'コウカ', 'Tro': 'トロイア',
       'Ism': 'イシュマール', 'Cen': 'セントリオン', 'Tah': 'タホウニア', 'Mna': 'マーナ', 'Ann': 'アンナ', 'Kra': 'クラプカ', 'Asw': 'アスワン', 'Sol': 'ソレル', 'Lyr': 'ライラー'}
SPKF = {'Lyr': 'FW_ライラー'}   # speaker field: PID_FW_ライラー (PID_ライラー is the story's Raksha); lyrah_speaker.py
PTV = 'None Greeting1 Greeting2 AfternoonGreeting1 AfternoonGreeting2 NightGreeting1 NightGreeting2 Calling1 Calling2 Calling3 CallingSavior Delight Angry Furious Sorrow Surprise Laughter Thought1 Thought2 Praise Gratitude GreatGratitude Resolve Despair Shock Amaze Bewilderment Contempt Positive Negative Please BringTopics CompileTopics ChangeTopics StartTopics EndTopics Suggestion Reply Yes No Apathy'.split()
PV = json.load(open('/home/claude/work155/partvoice.json'))
WANT = {'h': ['Delight', 'Laughter', 'Praise', 'Positive', 'Yes', 'Gratitude', 'Amaze', 'Surprise', 'Resolve'],
        'n': ['Thought1', 'Reply', 'Thought2', 'Yes', 'Suggestion', 'Resolve', 'Positive', 'BringTopics'],
        's': ['Sorrow', 'Bewilderment', 'Negative', 'Apathy', 'Contempt', 'Despair', 'No', 'Angry', 'Furious', 'Shock']}
# voiced-line references for units with few or no reaction clips (pools from pair_voice / b3_voice / c5_voice / gl_voice / voice4)
REF = {'Ish': dict(n=['MID_EV11_068_m01_007', 'MID_EV11_068_m01_003'], h=['MID_EV14_055_m01_011', 'MID_EV14_055_m01_022'], s=['MID_EV14_055_m01_029']),
       'Gan': dict(n=['MID_EV12_013_m01_014', 'MID_EV12_105_m01_001'], h=['MID_EV12_013_m01_014'], s=['MID_EV14_068_m01_017', 'MID_EV12_103_m01_005']),
       'Hyo': dict(n=['MID_EV12_015_m01_023'], h=['MID_EV12_015_m01_017'], s=['MID_EV12_104_m01_018', 'MID_EV12_034_m01_009']),
       'Day': dict(n=['MID_EV13_002_m01_018'], h=['MID_EV13_001_m01_034'], s=['MID_EV13_007_m01_051']),
       'Shi': dict(n=['MID_SC15_11_m06_001'], h=['MID_EV30_027_m01_048'], s=['MID_SC00_13_m09_002']),
       'Gil': dict(n=['MID_EV20_017_m01_025'], h=['MID_EV20_017_m01_025'], s=['MID_EV14_109_m01_004']),
       'Lec': dict(n=['MID_EV14_036_m01_015'], h=['MID_EV14_036_m01_015'], s=['MID_EV14_037_m01_007']),
       'Sol': dict(n=['MID_EV12_060_m01_019', 'MID_EV11_068_m01_012', 'MID_EV13_012_m01_024'], h=['MID_EV12_040_m01_014', 'MID_EV12_045_m01_011'], s=['MID_EV11_066_m01_057', 'MID_EV14_042_m01_047']),
       'Lyr': dict(n=['MID_EV12_034_m01_014', 'MID_EV11_037_m01_001', 'MID_EV12_019_m01_018'], h=['MID_EV11_003_m01_024', 'MID_SC12_16_m02_003'], s=['MID_EV12_013_m01_034', 'MID_EV12_031_m01_018', 'MID_EV12_013_m01_032'])}
HAPPY = {'ニコ', '喜び', '喜び同意', '歓喜', '期待', '安らぎ', '照れ', '喜び否定'}
SOUR = {'苦痛', '悔恨', '呆れ2', '呆れ', '嫌悪', '焦り', '困り', '落ち込み', '悲しみ', '悲しみ否定', '悲しみ同意', '怒り', '敵意', '苛立ち', '否定', 'ギュッ閉じ', '苦笑い'}
COMMON = ['真剣', '通常', 'ニコ', '期待', '企み', '呆れ2', '喜び同意', '苦痛', '驚き', '同意']
EXPR = json.load(open('/home/claude/voice29/expr.json')); MOT = json.load(open('/home/claude/voice29/motions.json'))
MOTDEF = ['EmoTalkMiddleStart', 'EmoNod1', 'EmoTalkActionM1', 'PoseHandWaistStart', 'EmoProudStart']
def mood(e): return 'h' if e in HAPPY else 's' if e in SOUR else 'n'
def allowed(code):
    own = [e for e, c in sorted(EXPR.get(SPK[code], {}).items(), key=lambda x: -x[1]) if e and '\r' not in e]
    return own + [e for e in COMMON if e not in own] if len(own) < 8 else own
def pick_expr(code, e):
    a = allowed(code)
    if e in a: return e
    same = [x for x in a if mood(x) == mood(e)]
    return (same or a)[0]
def wrap(t, li):
    if li == 0: return '\n'.join(textwrap.wrap(t, 52, break_long_words=False))
    if len(t) <= 22: return t
    best = None
    for k, ch in enumerate(t[:-1]):
        if ch in '，。！？…、；' and t[k + 1] not in '，。！？…、；”）':
            if best is None or abs(2 * (k + 1) - len(t)) < abs(2 * best - len(t)): best = k + 1
    if best is None: best = len(t) // 2
    return t[:best] + '\n' + t[best:]
def delete(M, lab):
    i = M.labels.pop(lab); M.bucket_order.remove(lab); del M.texts[i]
    if M.atr: del M.atr_recs[i]
    if M.tsy is not None: del M.tsy[i]
    if M.aocm is not None: del M.aocm[i]
    for k, v in M.labels.items():
        if v > i: M.labels[k] = v - 1
def load_data(only=None):
    D = collections.defaultdict(dict)
    for p in sorted(glob.glob('/home/claude/p1rec/hub29/d_*.py')):
        m = importlib.import_module(os.path.basename(p)[:-3])
        for code, months in m.D.items():
            if only and code not in only: continue
            for k, v in months.items():
                assert k not in D[code], (code, k, p); D[code][k] = v
    return D
def check(D):
    err = []
    for code, months in D.items():
        for k, (be, bc, lines) in months.items():
            if len(be) > 34 or len(bc) > 15: err.append((code, k, 'bubble long', be, bc))
            if not 2 <= len(lines) <= 4: err.append((code, k, 'line count', len(lines)))
            for en, cn, e in lines:
                if len(wrap(en, 0).split('\n')) > 2: err.append((code, k, 'EN >2 rows', en))
                if any(len(r) > 26 for r in wrap(cn, 1).split('\n')): err.append((code, k, 'CN row long', cn))
                if re.search(r'[A-Za-z]', cn): err.append((code, k, 'latin in CN', cn))
                if re.search(r'[぀-ヿ]', en + cn): err.append((code, k, 'kana', en, cn))
    return err
def run(D, write=True):
    van = {}; story = set()
    for lang in ('USen',):
        for f in glob.glob(V + lang + '/*.msbt.zst'):
            b = os.path.basename(f)
            if b.startswith('LG_'): continue
            try: M, _ = msbtx.load(f)
            except Exception: continue
            for t in M.texts: story.add(t.split(b'\0')[0])
    rep = collections.Counter(); skipped = []; plan = {}
    for lang, li in (('USen', 0), ('CNzh', 1)):
        files = collections.defaultdict(list)
        for code, months in D.items():
            for k in months: files[k].append(code)
        for k, codes in sorted(files.items()):
            part, mm = k.split('_'); fn = f'LG_{part}_M{mm}.msbt.zst'
            M, _ = msbtx.load(G + lang + '/' + fn); VM = msbtx.load(V + lang + '/' + fn)[0] if os.path.exists(V + lang + '/' + fn) else None
            vu = msbtx.load(V + 'USen/' + fn)[0] if os.path.exists(V + 'USen/' + fn) else None
            MU = msbtx.load(G + 'USen/' + fn)[0] if lang == 'CNzh' else M
            t0 = None
            def fget(i, n):
                o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail)
                return t[o:t.find(b'\0', o)].decode('utf8', 'replace') if 0 <= o < len(t) else ''
            def fset(i, n, val):
                off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
            # donor: a vanilla chat of this file with a bubble, <TH> and >= 2 lines
            dn = next(c for c in ('Kai', 'Led', 'Dit', 'Seo', 'Bel', 'Ven', 'Lou', 'Noc', 'Tal', 'Anh', 'Yan')
                      if VM and all(f'MID_LG{x}_{part}_M{mm}_{c}_m01{s}' in VM.labels and f'MID_LG{x}_{part}_M{mm}_{c}_m01{s}' in M.labels
                                    for x, s in (('A', ''), ('V', ''), ('V', '_001'), ('V', '_002'))))
            cnt = collections.Counter()
            for code in sorted(codes):
                be, bc, lines = D[code][k]; base = f'_{part}_M{mm}_{code}_m01'
                old = sorted(l for l in M.labels if re.fullmatch(r'MID_LG[AV]' + base + r'(_\d{3})?', l))
                prot = [l for l in old if (vu and l in vu.labels and l in MU.labels and vu.texts[vu.labels[l]] == MU.texts[MU.labels[l]])
                        or (re.search(r'_\d{3}$', l) and l in MU.labels and MU.texts[MU.labels[l]].split(b'\0')[0] in story and len(MU.texts[MU.labels[l]]) > 12)]
                if prot:
                    if lang == 'USen': skipped.append((k, code, prot[:2]))
                    continue
                for l in old: delete(M, l)
                spk = SPK[code]
                M.add('MID_LGA' + base, ('<BLN>' + (be, bc)[li] + '\x00').encode(), f'MID_LGA_{part}_M{mm}_{dn}_m01'); i = M.labels['MID_LGA' + base]
                for n in range(len(M.atr_pos)): fset(i, n, '')
                fset(i, 3, SPKF.get(code, spk))
                M.add('MID_LGV' + base, b'<TH>\x00', f'MID_LGV_{part}_M{mm}_{dn}_m01'); i = M.labels['MID_LGV' + base]
                for n in range(len(M.atr_pos)): fset(i, n, '')
                for j, (en, cn, e) in enumerate(lines):
                    lab = 'MID_LGV' + base + '_%03d' % (j + 1)
                    M.add(lab, (wrap((en, cn)[li], li) + '\x00').encode(), f'MID_LGV_{part}_M{mm}_{dn}_m01_' + ('001' if j == 0 else '002'))
                    i = M.labels[lab]
                    for n in range(len(M.atr_pos)): fset(i, n, '')
                    ex = pick_expr(code, e); md = mood(ex)
                    fset(i, 3, SPKF.get(code, spk)); fset(i, 6, ex)
                    if j == 0:
                        ms = [m for m, c in sorted(MOT.get(spk, {}).items(), key=lambda x: -x[1]) if not m.endswith('End') and m.startswith(('Emo', 'Pose'))] or MOTDEF
                        fset(i, 7, '拠点_会話開始(アクセス先, ,　%s)' % ms[(int(mm) + j) % len(ms)])
                    key = (k, code, j)
                    if lang == 'USen':
                        have = [x for x in (PV.get(spk) or []) if x in PTV]
                        q = cnt[(code, md)]; cnt[(code, md)] += 1
                        o = [x for x in WANT[md] if x in have]
                        r = REF.get(code, {}).get(md) or []
                        if len(have) >= 3 and o: plan[key] = ('ptv', o[q % len(o)])
                        elif r: plan[key] = ('ref', r[q % len(r)])
                        elif o: plan[key] = ('ptv', o[q % len(o)])
                        else:
                            anyp = [x for m2 in 'nhs' for x in WANT[m2] if x in have]
                            anyr = [x for m2 in 'nhs' for x in REF.get(code, {}).get(m2, [])]
                            plan[key] = ('ptv', anyp[q % len(anyp)]) if anyp else ('ref', anyr[q % len(anyr)]) if anyr else None
                    a = plan[key]; r = M.atr_recs[i]
                    if a is None: r[53] = 0; rep[(code, 'silent')] += 1
                    elif a[0] == 'ptv': r[53] = PTV.index(a[1]); rep[(code, 'clip')] += 1
                    else: r[53] = 0; fset(i, 14, a[1]); fset(i, 15, a[1]); rep[(code, 'ref')] += 1
            if write: open(G + lang + '/' + fn, 'wb').write(C.compress(M.encode()))
            B, _ = msbtx.load(G + lang + '/' + fn) if write else (M, None)
    return rep, skipped
if __name__ == '__main__':
    only = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else None
    D = load_data(only); err = check(D)
    for e in err: print('ERR', e)
    if err: sys.exit(1)
    rep, sk = run(D)
    print('chats', sum(len(v) for v in D.values()), 'lines/lang', sum(len(x[2]) for v in D.values() for x in v.values()))
    print('voice', dict(rep)); print('skipped (vanilla / story line kept):', sk)
