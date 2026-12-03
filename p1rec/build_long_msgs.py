"""Long's missing text (USen + CNzh): skill/item names, scout talk, scout info, gift reactions, meal lines, likes,
monthly hub lines for Parts 1-3. Entries are cloned from Castor's (same shape), speaker swapped to ロン, voice fields
pointed at Long's own short level-up clips."""
import sys, struct, re, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
VOX = ['MID_LevelUp_Lon0_00', 'MID_LevelUp_Lon0_01', 'MID_LevelUp_Lon0_02', 'MID_Skill_LevelUp_Lon0_00', 'MID_Skill_LevelUp_Lon0_02']
C = zstandard.ZstdCompressor(level=19)
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
def put(M, lab, txt, like, vox=None):
    b = (txt + '\x00').encode()
    if lab in M.labels: M.texts[M.labels[lab]] = b
    else: M.add(lab, b, like)
    i = M.labels[lab]
    if M.atr:
        for n in range(len(M.atr_pos)):
            v = fget(M, i, n)
            if v == 'カストール': fset(M, i, n, 'ロン')
            elif v.startswith('MID_'): fset(M, i, n, vox or '')
    return i

SK_T = {
 'MSID_FW_QiGong': ('Qi Gong', '气功'),
 'MSID_H_FW_QiGong': ('When attacking with gauntlets, the attack counts\nas magical and unit makes a follow-up.\nTrigger % = Mag.', '以拳套攻击时，该攻击视为魔法攻击，\n并必定追击。发动率=魔力。'),
 'MSID_FW_RevPalm': ('Reversing Palm', '逆转掌'),
 'MSID_FW_RevPalmP': ('Reversing Palm+', '逆转掌＋'),
 'MSID_H_FW_RevPalm': ("If unit's gauntlet attack hits, inflicts Str/Mag\nShift on foe. Trigger % = Mag.", '拳套攻击命中时，使敌人陷入力魔互换状态。\n发动率=魔力。'),
 'MSID_H_FW_RevPalmP': ("If unit's gauntlet attack hits, inflicts Str/Mag\nShift on foe.", '拳套攻击命中时，使敌人陷入力魔互换状态。'),
 'MSID_FW_YinYang': ('Yin-Yang Reversal', '阴阳逆转'),
 'MSID_H_FW_YinYang': ('Inflicts Str/Mag Shift on self.\nStr/Mag Shift: Swaps Str and Mag.', '使自身陷入力魔互换状态。\n力魔互换：力量与魔力互换。'),
}
IT_T = {'MIID_FW_QiCirc': ('Qi Circulation', '内息'), 'MIID_H_FW_QiCirc': ('Restores HP to unit or an adjacent ally.', '回复自身或相邻同伴的HP。')}
SCOUT = {
 'm01_001': ("A visitor. Forgive an old man for not rising at once.\nI am Long, of the village of Kunlun.", "有客人啊。恕老夫未能立刻起身。\n我是昆仑村的龙。"),
 'm01_002': ("I have walked this world longer than most. My fists\nstill remember what my knees would rather forget.", "老夫走过的路比多数人都长。\n膝盖想忘的事，这双拳头还记得。"),
 'm01_003': ("If your road has room for one more traveler, I would\nwalk it with you.", "若你的路上还容得下一个旅人，\n老夫愿与你同行。"),
 'm02_001': ("Then it is settled. All of life is training.", "那就这么定了。人生处处皆修行。"),
 'm02_002': ("Listen well, breathe deeply, and we shall get along.", "好好听，深呼吸，我们会相处得很好。"),
 'm03_001': ("As you wish. A journey begins when the traveler is\nready.", "随你的意。旅人准备好了，旅程才会开始。"),
 'm04_001': ("Hm. Your name has not yet reached these old ears.", "嗯。你的名字还未传到老夫耳中。"),
 'm04_002': ("Make yourself known in the world. Then come and\nspeak with me again.", "先在世间闯出名声，\n再来找老夫谈吧。"),
}
INFO = ("A wizened martial-arts master of Kunlun. Channels\nqi through his fists and mends his own wounds.", "昆仑村的老武术宗师。\n以拳运气，亦能自疗伤势。")
GIFT = {'BIRTHDAY': ("My birthday? I stopped counting long ago. Still,\nyou have my thanks.", "老夫的生日？早就不数了。\n不过，多谢你。"),
        'LESS': ("Hm. The thought is what matters.", "嗯。心意最重要。"),
        'NORMAL': ("For me? You are kind to an old wanderer.", "给我的？你对老旅人真是有心。"),
        'MORE': ("Oh! This will serve my training well. Thank you.", "哦！这对老夫的修行大有帮助。多谢。")}
MEAL = {'m01_01': ("Fresh greens, simply prepared. This is how one\nshould eat.", "新鲜蔬菜，简单烹调。\n吃饭就该这样。"),
        'm01_02': ("The body is a temple. Feed it well.", "身体如同庙宇。要好好供养。"),
        'm02_01': ("A fine meal. I am grateful for it.", "不错的一餐。老夫心怀感激。"),
        'm02_02': ("Chew slowly. Even eating is training.", "细嚼慢咽。吃饭也是修行。"),
        'm03_01': ("Sweet... Far too sweet for me.", "甜……对老夫来说太甜了。"),
        'm03_02': ("I shall finish it. Waste is the greater sin.", "老夫会吃完的。浪费才是更大的罪过。")}
LIKES = {'m01': ("That is not to my taste.", "这不合老夫口味。"), 'm02': ("It will suffice.", "尚可。"),
         'm03': ("Quite good.", "相当不错。"), 'm04': ("A meal worthy of Kunlun.", "这顿饭配得上昆仑。")}
# month key -> (balloon, line1, line2)
MON = {
 '1_02': (("The cold sharpens the mind.", "寒冷使人清醒。"), ("Winter mornings are best for training. The breath\nshows itself in the air.", "冬日清晨最适合修行。\n呼吸会在空气中显形。"), ("Come, stand with me a while. Feel the cold, and\nlet it pass through you.", "来，陪老夫站一会儿。\n感受寒冷，让它穿身而过。")),
 '1_03': (("The ice begins to yield.", "冰开始消融了。"), ("Even the hardest ice melts in its season. People\nare much the same.", "再坚硬的冰也会应时而融。\n人也是如此。"), ("Patience. That is the first lesson I gave Anatolia.", "耐心。那是老夫教给阿纳托利亚的第一课。")),
 '1_04': (("Spring has come.", "春天来了。"), ("The flowers here are different from Kunlun's. I\nfind I do not mind.", "这里的花与昆仑不同。\n老夫倒也不介意。"), ("A traveler learns to love what is in front of him.", "旅人要学会喜爱眼前之物。")),
 '1_05': (("Will you train with me?", "陪老夫练练？"), ("Your stance is too stiff. Loosen the shoulders,\nroot the feet.", "你的架势太僵了。\n肩膀放松，双脚扎根。"), ("Better. We shall make a martial artist of you yet.", "好多了。假以时日，你会成为武者的。")),
 '1_06': (("The heat tests us all.", "暑热考验着每个人。"), ("When it is hot, breathe slower. The body follows\nthe breath.", "天热时，呼吸要放慢。\n身随息动。"), ("And drink water. Wisdom is of little use to a\nman who has fainted.", "还要多喝水。\n晕倒的人，智慧也无用。")),
 '1_07': (("So much shouting.", "真是喧闹。"), ("The arena crowds cheer for blood. They mistake\nviolence for strength.", "斗技场的人群为鲜血喝彩。\n他们把暴力当成了力量。"), ("True strength is quiet. Remember that.", "真正的力量是安静的。记住这一点。")),
 '1_08': (("The stars are clear tonight.", "今夜星空清朗。"), ("In Kunlun we call it the sea of stars. I have\nmissed seeing it so plainly.", "在昆仑，我们称之为星海。\n老夫很怀念这般清晰的星空。"), ("Look up now and then. It puts our troubles in\ntheir proper size.", "偶尔抬头看看吧。\n烦恼自会显出它本来的大小。")),
 '1_09': (("Autumn. A good season.", "秋天。好时节。"), ("The harvest comes in. Vegetables are sweetest\nnow, in the only way I enjoy sweetness.", "收获的时候到了。此时的蔬菜最甜，\n这是老夫唯一喜欢的甜。"), ("Eat well before winter. The body remembers.", "入冬前要吃好。身体会记得的。")),
 '1_10': (("The city is uneasy.", "城里不太平。"), ("I have seen this look on soldiers before. It\nrarely ends well.", "老夫见过士兵们这种神情。\n很少有好结果。"), ("Stay calm. A still pond reflects the truth.", "保持冷静。止水方能映真。")),
 '1_11': (("The nights grow long.", "夜渐长了。"), ("Long nights are for reflection. I think often\nof my kin in Kunlun.", "长夜适合沉思。\n老夫常想起昆仑的族人。"), ("Forgive an old man his memories.", "请原谅老人的回忆。")),
 '1_12': (("Another year passes.", "又过了一年。"), ("I have seen many years end. Each one teaches\nsomething, if you listen.", "老夫见过许多年的终结。\n只要用心听，每一年都有所教。"), ("You listened well this year. That is rare.", "今年你听得很好。这很难得。")),
 '2_01': (("The world has shifted.", "世界变了。"), ("I foresaw Kunlun's fall. I did not foresee this.", "老夫预见了昆仑的陨落。\n却没预见到这个。"), ("Still, the breath continues. So must we.", "但呼吸仍在继续。我们也必须如此。")),
 '2_02': (("Guard your spirit.", "守住你的心神。"), ("Dark things walk the land. Fear is the door they\nenter by.", "黑暗之物行于大地。\n恐惧是它们进入的门。"), ("Keep that door shut, and stand beside me.", "把那扇门关好，站到老夫身边来。")),
 '2_03': (("You are weary.", "你累了。"), ("Rest is not weakness. Even the strongest bow\nmust be unstrung.", "休息不是软弱。\n再强的弓也要松弦。"), ("Sleep. I will keep the watch tonight.", "去睡吧。今晚老夫来守夜。")),
 '2_04': (("The end of this road nears.", "这条路快到尽头了。"), ("Whatever waits ahead, we face it as we have\ntrained: one breath at a time.", "无论前方有什么，\n我们都按修行那样面对：一呼一吸。"), ("I am glad to walk it with you.", "老夫很高兴能与你同行。")),
 '3_02': (("Winter again.", "又是冬天。"), ("Five years. My knees feel every one of them.", "五年了。老夫的膝盖每一年都记得。"), ("But my fists are as stubborn as ever.", "不过这双拳头还是一样倔。")),
 '3_03': (("The thaw comes.", "解冻了。"), ("Anatolia has grown. A teacher's proudest day is\nwhen he is no longer needed.", "阿纳托利亚长大了。\n师父最骄傲的日子，就是不再被需要的那天。"), ("...Though I would not mind being asked now and\nthen.", "……不过偶尔来问问老夫也无妨。")),
 '3_04': (("New leaves.", "新叶。"), ("The land is healing, slowly. Like a body after\na long illness.", "大地在慢慢愈合。\n就像久病之后的身体。"), ("We must not rush it. Nor ourselves.", "不可操之过急。对自己也是。")),
 '3_05': (("A fine day for training.", "修行的好日子。"), ("The young ones ask me for secret techniques.\nThere is only one: do not stop.", "年轻人向老夫讨秘技。\n秘技只有一个：不要停。"), ("They never believe me. You do, I hope.", "他们从来不信。希望你信。")),
 '3_06': (("We are close now.", "快了。"), ("I have traveled my whole life. This may be the\nlast great journey.", "老夫旅行了一辈子。\n这也许是最后一次大旅程。"), ("Let us finish it well, and then look at the\nstars together.", "让我们好好走完它，\n然后一起看星星吧。")),
}
S = SK(G + 'GameData/Skill.bin'); S.sptr('SID_FW_逆掌＋', 0, 'MSID_FW_RevPalmP'); S.save(G + 'GameData/Skill.bin')
log = []
for lang, li in (('USen', 0), ('CNzh', 1)):
    d = G + f'Msg/{lang}/'
    def run(fn, items):
        M, _ = msbtx.load(d + fn); n0 = len(M.labels)
        for k, (lab, txt, like) in enumerate(items):
            vox = VOX[k % len(VOX)] if txt != '<TH>' else None
            put(M, lab, txt, like, vox)
        open(d + fn, 'wb').write(C.compress(M.encode())); log.append((lang, fn, len(M.labels) - n0))
    run('Skill.msbt.zst', [(l, t[li], 'MSID_H_FWMOD_NimbleAvoid' if '_H_' in l else 'MSID_FWMOD_NimbleAvoid') for l, t in SK_T.items()])
    run('Item.msbt.zst', [(l, t[li], 'MIID_H_Heal' if '_H_' in l else 'MIID_Heal') for l, t in IT_T.items()])
    it = []
    for m in ('m01', 'm02', 'm03', 'm04'):
        it.append((f'MID_LGV_Scout_Lon_{m}', '<TH>', f'MID_LGV_Scout_Cas_{m}'))
        for k, t in SCOUT.items():
            if k.startswith(m): it.append((f'MID_LGV_Scout_Lon_{k}', t[li], f'MID_LGV_Scout_Cas_{k}'))
    run('Scout.msbt.zst', it)
    run('ScoutInfo.msbt.zst', [('MID_ScoutInfo_Characteristic_Lon', INFO[li], 'MID_ScoutInfo_Characteristic_Cas')])
    it = []
    for kind, t in GIFT.items():
        b = f'MID_GiftReaction_Gratitude_{kind}_%s_m01'
        it += [(b % 'Lon', '<TH>', b % 'Cas'), (b % 'Lon' + '_001', t[li], b % 'Cas' + '_001')]
    run('GiftReaction.msbt.zst', it)
    run('Meal.msbt.zst', [(f'MID_SV_Meal_Lon_{k}', t[li], f'MID_SV_Meal_Cas_{k}') for k, t in MEAL.items()])
    run('LikesDislikes.msbt.zst', [(f'MID_Likes_Lon_{k}', t[li], f'MID_Likes_Cas_{k}') for k, t in LIKES.items()])
    for pm, (bal, l1, l2) in MON.items():
        part, mm = pm.split('_'); b = f'_{part}_M{mm}_%s_m01'
        run(f'LG_{part}_M{mm}.msbt.zst', [('MID_LGA' + b % 'Lon', '<BLN>' + bal[li], 'MID_LGA' + b % 'Cas'),
                                          ('MID_LGV' + b % 'Lon', '<TH>', 'MID_LGV' + b % 'Cas'),
                                          ('MID_LGV' + b % 'Lon' + '_001', l1[li], 'MID_LGV' + b % 'Cas' + '_001'),
                                          ('MID_LGV' + b % 'Lon' + '_002', l2[li], 'MID_LGV' + b % 'Cas' + '_002')])
print(sum(x[2] for x in log), 'entries added;', len(log), 'file writes')
