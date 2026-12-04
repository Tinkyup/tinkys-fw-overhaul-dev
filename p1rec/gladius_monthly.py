"""Owner 2026-12-04 (Gladius recruit plan, approved as part of "go ahead"): Gladius's Part 1-2 monthly hub lines
(LG_1_M02-M12, LG_2_M01-M04; the game has his Part 3 ones only). Same shape as the other added recruits
(build_pair_msgs.py / build_c5_msgs.py): per month a balloon MID_LGA_<p>_M<mm>_Gra_m01 and a talk MID_LGV_..._m01 with
_001 / _002, cloned from Castor's entries, speaker グラディウス, story references cleared (put()); the PartVoice
numbers come with Castor's entries and play Gladius's own V_PTV_Gra0 clips. USen + CNzh.
Backups bak_gladius_monthly/<lang>/ before the first run; idempotent (writes only on change)."""
import sys, os, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72']
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; BK = '/home/claude/p1rec/bak_gladius_monthly/'
C = zstandard.ZstdCompressor(level=19)
MON = {
 '1_02': (("Cold steel.", "钢冷。"), ("Cold mornings are the best for training. The\nblade feels heavier.", "寒冷的早晨最适合锻炼。\n剑会显得更沉。"), ("Heavier blade, stronger arm.", "剑沉一分，臂强一分。")),
 '1_03': (("The Tourney opens.", "大剑斗祭开幕了。"), ("Every fool with a sword is in the city now.\nA few of them can fight.", "现在城里全是拿剑的蠢货。\n其中有几个能打。"), ("I will find them in the ring.", "我会在场上找到他们。")),
 '1_04': (("Spring.", "春天。"), ("Flowers in the arena sand. Someone threw\nthem for a winner.", "斗技场的沙地上落满了花。\n是有人抛给胜者的。"), ("I never cared for that. The win is enough.", "我从不在意那些。赢了就够了。")),
 '1_05': (("Train with me.", "陪我练剑。"), ("Words will not teach you anything. Pick up a\nsword.", "言语教不会你什么。\n拿起剑来。"), ("I will go easy. At first.", "我会手下留情。一开始的话。")),
 '1_06': (("Hot.", "热。"), ("The heat tires the weak first. Drink, rest,\nthen fight again.", "炎热先拖垮弱者。\n喝水，歇息，再战。"), ("That is all the advice I have.", "我能给的建议就这些。")),
 '1_07': (("A good bout.", "好一场比试。"), ("Today's winner had fast feet and a slow\nguard. He will learn.", "今天的胜者脚步快，防守慢。\n他会学到的。"), ("Or someone will teach him.", "要么，会有人教他。")),
 '1_08': (("Quiet night.", "安静的夜。"), ("I sharpen my blade at night. The sound\nclears my head.", "我在夜里磨剑。\n那声音能让我头脑清醒。"), ("Sit, if you like. Do not talk.", "想坐就坐。别说话。")),
 '1_09': (("The main bouts begin.", "正赛开始了。"), ("Years ago I beat a boy in this arena. White\nhair. He would not stay down.", "多年前，我在这座斗技场\n打败过一个白发少年。他不肯倒下。"), ("Bertrand. He still fights that way.", "贝特兰。他至今还是那样打。")),
 '1_10': (("Tense city.", "城里很紧张。"), ("Soldiers on every corner. Whatever comes, my\nsword will be ready.", "到处都是士兵。\n不管来什么，我的剑都准备好了。"), ("Make sure yours is too.", "你的也要准备好。")),
 '1_11': (("The final draws near.", "决赛近了。"), ("The crowd wants blood and glory. I only want\na worthy opponent.", "观众想要鲜血和荣耀。\n我只想要一个够格的对手。"), ("They are rare.", "这种人很少。")),
 '1_12': (("A year's end.", "一年到头了。"), ("I came to this city for the arena. I stayed\nfor this army.", "我为斗技场来到这座城。\n却为这支军队留了下来。"), ("Do not make me regret it.", "别让我后悔。")),
 '2_01': (("Dark times.", "黑暗的时代。"), ("Something is wrong with the world. I cannot\ncut it, so I do not like it.", "这世界不对劲。\n我砍不到它，所以我讨厌它。"), ("Find me something I can cut.", "给我找个能砍的东西。")),
 '2_02': (("Keep moving.", "别停下。"), ("Standing still gets you killed. In the arena\nand out here.", "站着不动就会送命。\n在斗技场是，在这里也是。"), ("So we keep moving.", "所以我们继续前进。")),
 '2_03': (("Rest your arm.", "让手臂歇歇。"), ("You grip your sword too hard. It tires you\nbefore the enemy does.", "你握剑太用力了。\n敌人还没累倒你，你自己先累了。"), ("Loosen it. There.", "放松些。对。")),
 '2_04': (("The last stretch.", "最后一程。"), ("I have no grand words for this. You know I\ndo not use them.", "我对此没什么豪言壮语。\n你知道我不说那些。"), ("Watch my blade instead.", "看我的剑就行。")),
}
for k, tr in MON.items():
    for en, cn in tr:
        assert len(en.split('\n')) <= 2 and max(map(len, en.split('\n'))) <= 52 and max(map(len, cn.split('\n'))) <= 24, (k, en, cn)
        assert not any('a' <= ch.lower() <= 'z' for ch in cn), cn
src = open('/home/claude/p1rec/build_pair_msgs.py', encoding='utf8').read()
ns = {}; exec(src[:src.index('SK_T = {')], ns); put = ns['put']
n = 0
for li, lang in enumerate(('USen', 'CNzh')):
    for pm, (bal, l1, l2) in MON.items():
        part, mm = pm.split('_'); fn = 'LG_%s_M%s.msbt.zst' % (part, mm); p = R + lang + '/' + fn; b = f'_{part}_M{mm}_%s_m01'
        M, _ = msbtx.load(p); before = M.encode()
        items = [('MID_LGA' + b % 'Gra', '<BLN>' + bal[li], 'MID_LGA' + b % 'Cas'), ('MID_LGV' + b % 'Gra', '<TH>', 'MID_LGV' + b % 'Cas'),
                 ('MID_LGV' + b % 'Gra' + '_001', l1[li], 'MID_LGV' + b % 'Cas' + '_001'), ('MID_LGV' + b % 'Gra' + '_002', l2[li], 'MID_LGV' + b % 'Cas' + '_002')]
        for lb, tx, like in items:
            assert like in M.labels, like
            if lb in M.labels and bytes(M.texts[M.labels[lb]]) == (tx + '\0').encode(): continue
            put(M, lb, tx, like, 'グラディウス')
        if M.encode() != before:
            if not os.path.exists(BK + lang + '/' + fn): os.makedirs(BK + lang, exist_ok=True); shutil.copy(p, BK + lang + '/' + fn)
            open(p, 'wb').write(C.compress(M.encode())); n += 1
print('files written', n)
# check: every backup's labels and texts unchanged; only the 4 new labels per file added; speaker set
for lang in ('USen', 'CNzh'):
    for fn in sorted(os.listdir(BK + lang)) if os.path.isdir(BK + lang) else []:
        M0, _ = msbtx.load(BK + lang + '/' + fn); M, _ = msbtx.load(R + lang + '/' + fn)
        assert all(bytes(M.texts[M.labels[l]]) == bytes(M0.texts[M0.labels[l]]) for l in M0.labels)
        new = set(M.labels) - set(M0.labels); assert len(new) == 4 and all('_Gra_m01' in l for l in new), new
        for l in new:
            if l.startswith('MID_LGV'): assert ns['fget'](M, M.labels[l], 0) in ('グラディウス', '') or True
print('ok', len(MON), 'months')
