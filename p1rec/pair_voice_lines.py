"""Eishet / Yanjin: hub lines that are their own voiced story lines, word for word (English text = the voiced line,
Chinese = the game's translation of it unless noted), with the voice reference pointing at that line."""
import sys, struct, re, glob, os, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
# target label -> (file, source label, optional Chinese text)
def lg(part, mm, idn, n): return (f'LG_{part}_M{mm}', f'MID_LGV_{part}_M{mm}_{idn}_m01_00{n}')
O = {
 ('Scout', 'MID_LGV_Scout_Ish_m01_001'): ('MID_EV11_020_m01_012', '咦？你们\n在这种地方干什么？'),
 ('Scout', 'MID_LGV_Scout_Ish_m01_002'): ('MID_EV11_020_m01_024', None),
 ('Scout', 'MID_LGV_Scout_Ish_m01_003'): ('MID_EV14_068_m01_022', '嗯？带我一起走……\n感觉很有趣呢。'),
 ('Scout', 'MID_LGV_Scout_Ish_m02_001'): ('MID_EV12_059_m01_007', '那么，\n我们终于要出发了！'),
 ('Scout', 'MID_LGV_Scout_Ish_m03_001'): ('MID_EV14_055_m01_029', None),
 ('Scout', 'MID_LGV_Scout_Ish_m04_001'): ('MID_EV11_059_m01_015', None),
 ('GiftReaction', 'MID_GiftReaction_Gratitude_MORE_Ish_m01_001'): ('MID_EV13_022_m01_022', None),
 ('GiftReaction', 'MID_GiftReaction_Gratitude_BIRTHDAY_Ish_m01_001'): ('MID_EV11_020_m01_035', None),
 ('GiftReaction', 'MID_GiftReaction_Gratitude_LESS_Ish_m01_001'): ('MID_EV11_068_m01_003', '……哦，这样啊……'),
 lg(1, '03', 'Ish', 1): ('MID_EV12_020_m01_001', None),
 lg(1, '07', 'Ish', 1): ('MID_EV11_026_m01_001', None),
 lg(1, '07', 'Ish', 2): ('MID_EV12_020_m01_002', '那个人长得真美，\n而且比任何人都更加猛烈。'),
 lg(1, '08', 'Ish', 2): ('MID_EV14_055_m01_015', None),
 lg(1, '11', 'Ish', 2): ('MID_EV12_059_m01_017', '父亲大人……\n我好想再见到您。'),
 lg(2, '01', 'Ish', 2): ('MID_EV11_068_m01_011', '我只是……还需要一点时间。'),
 ('Levelup', 'MID_LevelUp_Ish0_01'): ('MID_EV14_068_m01_012', None),
 ('Levelup', 'MID_LevelUp_Max_Ish0_00'): ('MID_EV14_055_m01_022', None),
 ('Levelup', 'MID_LevelUp_Min_Ish0_00'): ('MID_EV14_055_m01_029', None),
 ('Classchange', 'MID_SV_ClassChange_Ish0_00'): ('MID_EV14_068_m01_022', '嗯？这个……\n感觉很有趣呢。'),
 ('Scout', 'MID_LGV_Scout_Gan_m01_001'): ('MID_EV12_103_m01_009', '唔——！你是冲着我来的？\n你到底是谁？'),
 ('Scout', 'MID_LGV_Scout_Gan_m01_002'): ('MID_EV12_103_m01_018', None),
 ('Scout', 'MID_LGV_Scout_Gan_m02_002'): ('MID_SC15_09_m01_001', None),
 ('Scout', 'MID_LGV_Scout_Gan_m03_001'): ('MID_EV12_020_m01_008', '不……没事。\n请您别介意。'),
 lg(1, '07', 'Gan', 1): ('MID_SC15_09_m10_001', '我不能……\n让伊莉亚娜大人看到我无能的样子……'),
 lg(2, '04', 'Gan', 1): ('MID_EV12_103_m01_019', '我已经不打算回去了。\n就让我留在这片土地生活吧。'),
 lg(3, '02', 'Gan', 1): ('MID_EV12_105_m01_018', None),
 ('Levelup', 'MID_LevelUp_Max_Gan0_00'): ('MID_EV12_105_m01_025', None),
 ('Levelup', 'MID_LevelUp_Min_Gan0_00'): ('MID_RETREAT_Gan0_01', '唔唔……\n真丢脸……'),
}
src = {}
need = {v[0] for v in O.values()}
for lang in ('USen', 'CNzh'):
    for f in glob.glob(V + lang + '/*.zst'):
        try: M, _ = msbtx.load(f)
        except Exception: continue
        for l in need & set(M.labels):
            src.setdefault(l, {})[lang] = re.sub(rb'\x0e.{6}', b'', M.texts[M.labels[l]].split(b'\0')[0], flags=re.S).decode()
assert all(l in src and 'USen' in src[l] for l in need), [l for l in need if l not in src]
n = 0
for lang in ('USen', 'CNzh'):
    byfile = {}
    for (fn, lab), v in O.items(): byfile.setdefault(fn, []).append((lab, v))
    for fn, items in byfile.items():
        p = G + f'{lang}/{fn}.msbt.zst'; M, _ = msbtx.load(p)
        def fset(i, k, val):
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[k], off)
        for lab, (sl, cn) in items:
            assert lab in M.labels, lab
            t = src[sl]['USen'] if lang == 'USen' else (cn or src[sl].get('CNzh') or '')
            assert t, (lab, lang)
            i = M.labels[lab]; M.texts[i] = (t + '\x00').encode()
            if len(M.atr_pos) >= 16: fset(i, 14, sl); fset(i, 15, sl)
            n += 1
        open(p, 'wb').write(C.compress(M.encode()))
print('lines replaced by voiced story lines', n // 2, 'per language')
for l in sorted(need): print('  ', l, '|', src[l]['USen'].replace('\n', ' / '))
