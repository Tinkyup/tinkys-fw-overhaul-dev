"""Text for Eishet and Yanjin (USen + CNzh): skill / spell names and helps, scout talk, scout info, gift reactions, meal
lines, likes, monthly hub lines for Parts 1-3. Entries cloned from Castor's (same shape) with the speaker swapped.
Neither has short voice clips, so the voice fields are left empty (lines are silent)."""
import sys, struct, re, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
C = zstandard.ZstdCompressor(level=19)
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
def put(M, lab, txt, like, spk=None):
    b = (txt + '\x00').encode()
    if lab in M.labels: M.texts[M.labels[lab]] = b
    else: M.add(lab, b, like)
    i = M.labels[lab]
    if M.atr and spk:
        for n in range(len(M.atr_pos)):
            v = fget(M, i, n)
            if v == 'カストール': fset(M, i, n, spk)
            elif v.startswith('MID_'): fset(M, i, n, '')
    return i
SK_T = {
 'MSID_FW_DevTide': ('Devoted Tide', '献身之潮'),
 'MSID_H_FW_DevTide': ('Unit recovers HP equal to half the damage\nthey deal. Trigger % = Lck.', '根据幸运%几率发动。\n以所造成伤害的一半回复自身HP。'),
 'MSID_FW_Undertow': ('Undertow', '引潮'), 'MSID_FW_UndertowP': ('Undertow+', '引潮＋'),
 'MSID_H_FW_Undertow': ("If unit's attack hits, inflicts Slow on foe.\nTrigger % = Str.", '攻击命中时，\n根据力量%几率发动。\n使敌人陷入钝化状态。'),
 'MSID_H_FW_UndertowP': ("If unit's attack hits, inflicts Slow on foe.", '攻击命中时，\n使敌人陷入钝化状态。'),
 'MSID_FW_UCls_Ish': ('Unending Vigil', '无尽守望'),
 'MSID_H_FW_UCls_Ish': ('[The Eternal] After combat, restores a little HP.\nUnit cannot suffer a follow-up during combat.\nTrigger % = Lck.', '【永霸神将】战斗后，小幅回复自己的HP。\n根据幸运%几率发动。\n战斗中不会受到追击。'),
 'MSID_FW_Furnace': ('Furnace Heart', '炉心'),
 'MSID_H_FW_Furnace': ('If unit attacks first, grants Atk+4 and Hit+15\nduring combat.', '若战斗时为先攻，\n攻击+4、命中+15。'),
 'MSID_FW_Ember': ('Ember Mark', '余烬之印'), 'MSID_FW_EmberP': ('Ember Mark+', '余烬之印＋'),
 'MSID_H_FW_Ember': ("If unit's magical attack hits, inflicts Def/Res\nShift on foe. Trigger % = Mag.", '魔法命中时，\n根据魔力%几率发动。\n使敌人陷入防转状态。'),
 'MSID_H_FW_EmberP': ("If unit's magical attack hits, inflicts Def/Res\nShift on foe.", '魔法命中时，\n使敌人陷入防转状态。'),
 'MSID_FW_UCls_Gan': ('Silent Liturgy', '静默祷文'),
 'MSID_H_FW_UCls_Gan': ("[Druid] Deals at least 8 damage. If unit's magical\nattack hits, inflicts Silence on foe.\nTrigger % = Mag ÷ 2.", '【德鲁伊】至少给予8点伤害。魔法命中时，\n根据（魔力÷2）%几率发动。\n使敌人陷入魔封状态。'),
 'MSID_FW_AbyssVigor': ('Abyssal Vigor', '冥渊之力'),
}
IT_T = {'MIID_FW_DrownedLegion': ('Drowned Legion', '溺亡军势'),
        'MIID_H_FW_DrownedLegion': ('Summons three mummies from the underworld.', '召唤三具冥界的木乃伊。'),
        'MIID_FW_AbyssVigor': ('Abyssal Vigor', '冥渊之力'),
        'MIID_H_FW_AbyssVigor': ('Dark magic that fills the caster with the\nunderworld\'s might. Grants Str+8 to self.', '以冥界之力充盈自身的暗魔法。\n自身的力量+8。')}
CH = {}
CH['Ish'] = dict(spk='イシエト',
 SCOUT={
 'm01_001': ("Oh! A visitor. Look, Babbu, someone actually came\nto see us.", "哎呀！有客人。你看，小奥托，\n真的有人来找我们了。"),
 'm01_002': ("Most people know me as Iliana. You may call me\nEishet. I'm in a generous mood.", "多数人只知道我叫伊莉亚娜。\n你可以叫我伊谢艾特。我今天心情好。"),
 'm01_003': ("I'm so very bored. If you promise to keep things\ninteresting, I might come along.", "我实在太无聊了。只要你保证有趣，\n我也许会跟你走。"),
 'm02_001': ("Then it's decided! Don't look so nervous. I only\nbite when I'm told to.", "那就这么定了！别那么紧张。\n没人下令，我是不咬人的。"),
 'm02_002': ("Come, Babbu. We have a new toy to play with.", "走吧，小奥托。我们有新玩具了。"),
 'm03_001': ("Hmph. Keeping a lady waiting. Babbu will remember\nthis.", "哼。居然让淑女等着。\n小奥托会记住这件事的。"),
 'm04_001': ("You? I've never even heard your name.", "你？我连你的名字都没听说过。"),
 'm04_002': ("Go and do something worth watching. Then we'll\ntalk.", "去做点值得一看的事吧。\n到时候再来谈。"),
 },
 INFO=("A daughter of the underworld who walks Dagsion\nas the goddess Iliana. Mends herself as she fights.", "以女神伊莉亚娜之名行走于达格西昂的冥界之女。\n能在战斗中治愈自身。"),
 GIFT={'BIRTHDAY': ("My birthday? You remembered! Father never did...\nBabbu, we like this one.", "我的生日？你居然记得！父亲从来不记得……\n小奥托，我们喜欢这个人。"),
       'LESS': ("Oh. How... thoughtful. I suppose.", "哦。真是……有心了。大概吧。"),
       'NORMAL': ("For me? I'll allow it.", "给我的？那我就收下了。"),
       'MORE': ("Ooh! Sweet things for me? You do know how to\ntreat a lady!", "哇！给我的甜食？\n你真懂得怎么对待淑女！")},
 MEAL={'m01_01': ("Sweets! Babbu, look! Oh, you can't eat. More\nfor me.", "甜点！小奥托，快看！哦，你不能吃。\n那就都归我了。"),
       'm01_02': ("Mmm. I could get used to this.", "嗯。我可以习惯这种日子。"),
       'm02_01': ("Not bad. The company is tolerable too.", "还不错。同桌的人也还过得去。"),
       'm02_02': ("Eating with others. How strange and warm.", "和别人一起吃饭。真奇怪，又很温暖。"),
       'm03_01': ("Ugh. Vegetables. Is this a punishment?", "呃。蔬菜。这是在惩罚我吗？"),
       'm03_02': ("Babbu says I don't have to finish it.", "小奥托说我不用吃完。")},
 LIKES={'m01': ("I'm not eating that.", "我才不吃那个。"), 'm02': ("Acceptable.", "勉强可以。"),
        'm03': ("Oh, that's quite nice.", "哦，这个挺不错。"), 'm04': ("Delightful! Again, again!", "太棒了！再来，再来！")},
 MON={
 '1_02': (("It's cold. Hold me, Babbu.", "好冷。抱紧我，小奥托。"), ("Winter in Dagsion is so dull. Nobody fights\nproperly when their fingers are numb.", "达格西昂的冬天真无聊。\n手指冻僵了，谁都打不好。"), ("Entertain me until spring, won't you?", "陪我解闷到春天吧，好不好？")),
 '1_03': (("Something is stirring.", "有什么在蠢蠢欲动。"), ("Can you feel it? The whole city is holding its\nbreath for the arena.", "你感觉到了吗？\n整座城都在为斗技场屏息。"), ("I do love it when people are about to hurt\neach other.", "我最喜欢大家快要互相伤害的时候了。")),
 '1_04': (("Flowers. How fleeting.", "花。真是短暂。"), ("They bloom, they wilt. Mortals find that\nbeautiful. I find it funny.", "开了又谢。凡人觉得美。\n我觉得好笑。"), ("Don't frown. I'm trying to be honest with you.", "别皱眉。我可是在对你说实话。")),
 '1_05': (("Play with me.", "陪我玩。"), ("Babbu wants a tea party. You're invited. That\nis a great honor, you know.", "小奥托想开茶会。你被邀请了。\n这可是莫大的荣幸哦。"), ("Sit. Smile. And bring sweets next time.", "坐下。笑一笑。下次记得带甜点。")),
 '1_06': (("Too hot. I'm melting.", "太热了。我要化了。"), ("Carry my parasol. No? Then at least stand\nwhere you block the sun.", "帮我撑伞。不要？\n那至少站到能挡太阳的地方。"), ("There. You make a passable shade.", "很好。你当遮阳的还算合格。")),
 '1_07': (("What a splendid bout!", "多精彩的比试！"), ("Did you hear that crowd? A hundred hearts\nbeating as one, all hoping for blood.", "听到那欢呼了吗？上百颗心一起跳动，\n全都盼着见血。"), ("People are at their most honest in the stands.", "人在看台上的时候最诚实。")),
 '1_08': (("The stars are watching.", "星星在看着呢。"), ("My sisters used to say the stars are Father's\neyes. I never believed them.", "姐姐们常说星星是父亲的眼睛。\n我从来不信。"), ("...If they were, he'd look at me more often.", "……如果是的话，他应该会多看看我。")),
 '1_09': (("Harvest sweets!", "丰收的甜点！"), ("Autumn means candied fruit. It is the one\ngood thing mortals ever invented.", "秋天就是蜜饯的季节。\n这是凡人发明的唯一好东西。"), ("Share yours. I'm asking nicely.", "把你的分给我。我可是在好好拜托你。")),
 '1_10': (("Everyone is so tense.", "大家都好紧张。"), ("Soldiers everywhere, whispering. I do so enjoy\na city that's about to break.", "到处是窃窃私语的士兵。\n我最喜欢快要崩溃的城市了。"), ("Oh, don't worry. I'll be on your side. Today.", "哦，别担心。我会站在你这边。今天是。")),
 '1_11': (("The nights are long.", "夜好长。"), ("I don't sleep much. Babbu keeps watch, and I\ncount the things I've never had.", "我不怎么睡。小奥托守夜，\n我数着自己从未拥有的东西。"), ("It's a long list. Sit with me a while.", "清单很长。陪我坐一会儿吧。")),
 '1_12': (("A year already?", "已经一年了？"), ("How odd. I didn't expect to still be amused\nby you.", "真奇怪。没想到我到现在还觉得你有趣。"), ("Don't let it go to your head.", "别得意忘形。")),
 '2_01': (("Everything has changed.", "一切都变了。"), ("So the world finally cracked. I thought I'd\nenjoy it more than this.", "世界终于裂开了。\n我还以为自己会更开心一点。"), ("Babbu thinks so too. Don't you, Babbu?", "小奥托也这么想。对吧，小奥托？")),
 '2_02': (("I know those shadows.", "我认得那些影子。"), ("They come from home. My home. It isn't a\nplace you'd want to visit.", "它们来自故乡。我的故乡。\n那不是你会想去的地方。"), ("Stay close. They listen to me. Mostly.", "别离我太远。它们听我的话。大体上。")),
 '2_03': (("You look terrible.", "你看起来糟透了。"), ("Rest. If you fall over, who will bring me\nsweets?", "去休息。你要是倒下了，\n谁给我带甜点？"), ("...That was concern. Learn to recognize it.", "……刚才那是关心。学着分辨一下。")),
 '2_04': (("It's almost over.", "快结束了。"), ("Whatever happens next, I chose to be here.\nNobody ordered me. That's new.", "不管接下来发生什么，是我自己选择留在这里。\n没人命令我。这还是头一回。"), ("I rather like it.", "我还挺喜欢的。")),
 '3_02': (("Five years. Hmph.", "五年了。哼。"), ("You got older. I didn't. It's very unfair of\nyou to change without me.", "你变老了。我没有。\n丢下我自己改变，太不公平了。"), ("Babbu hasn't changed either. Good Babbu.", "小奥托也没变。乖小奥托。")),
 '3_03': (("The snow is leaving.", "雪要化了。"), ("I used to think one good thing would never\ncome to me. Not one.", "我以前觉得好事永远轮不到我。\n一件都没有。"), ("I may have miscounted.", "也许是我数错了。")),
 '3_04': (("Spring again.", "又是春天。"), ("The flowers still wilt. But I've started to\nlook forward to the next ones.", "花还是会谢。\n但我开始期待下一次花开了。"), ("Tell no one. Especially my sisters.", "不许告诉别人。尤其是我的姐姐们。")),
 '3_05': (("Tea party. Now.", "茶会。现在。"), ("Babbu saved you a seat. He doesn't do that\nfor just anyone.", "小奥托给你留了座位。\n他可不是对谁都这样。"), ("Neither do I.", "我也是。")),
 '3_06': (("We're close.", "快到了。"), ("When this is finished, I want to see\nsomething beautiful. You'll show me.", "等这一切结束，我想看点美丽的东西。\n你要带我去看。"), ("That wasn't a request.", "这可不是请求。")),
 })
CH['Gan'] = dict(spk='ガンシン',
 SCOUT={
 'm01_001': ("You have business with me? Forgive the\nstiffness. I am Yanjin.", "您找我有事？请原谅我的生硬。\n我是岩进。"),
 'm01_002': ("I serve Lady Iliana. Every turn of my Heart\nCore is hers.", "我侍奉伊莉亚娜大人。\n我心核的每一次转动都属于她。"),
 'm01_003': ("If my lady walks your road, then so do I.\nI ask only to stand near her.", "若大人与您同行，我亦同行。\n我只求能站在她身旁。"),
 'm02_001': ("Then I am yours to command, as far as my\nlady permits.", "那么在大人允许的范围内，\n我听凭您差遣。"),
 'm02_002': ("Apologies in advance. I am not the merciful\ntype.", "先行致歉。我并非心慈手软之人。"),
 'm03_001': ("Understood. I shall wait. Waiting is a thing\nI do well.", "明白了。我会等。\n等待是我擅长的事。"),
 'm04_001': ("I do not know your name. Neither does my\nlady.", "我不知道您的名字。\n大人也不知道。"),
 'm04_002': ("Become someone worth her notice. Then come\nagain.", "请先成为值得她留意的人。\n然后再来。"),
 },
 INFO=("A devotee of Lady Iliana with a furnace for a\nheart. Wields dark magic and the bow.", "以熔炉为心的伊莉亚娜大人的信徒。\n擅使暗魔法与弓。"),
 GIFT={'BIRTHDAY': ("The day I was first lit? I had not thought\nanyone would mark it. Thank you.", "我初次被点燃的日子？\n没想到会有人记得。谢谢您。"),
       'LESS': ("I see. I will keep it.", "我明白了。我会收着的。"),
       'NORMAL': ("A gift. You are considerate.", "礼物。您真周到。"),
       'MORE': ("This is... I am moved. I did not know I\ncould be.", "这……我很感动。\n我不知道自己还能感动。")},
 MEAL={'m01_01': ("Unusual flavors. My furnace approves.", "少见的味道。我的熔炉很满意。"),
       'm01_02': ("I shall remember this meal precisely.", "我会分毫不差地记住这一餐。"),
       'm02_01': ("Sufficient fuel. Thank you.", "燃料充足。谢谢您。"),
       'm02_02': ("Eating in company is more efficient than I\nexpected.", "与人同桌用餐，比我预想的更有效率。"),
       'm03_01': ("Sweet. Excessively so.", "甜。甜得过分了。"),
       'm03_02': ("I will finish it. My lady dislikes waste.", "我会吃完。大人不喜欢浪费。")},
 LIKES={'m01': ("I would rather not.", "还是免了。"), 'm02': ("It is fuel.", "可作燃料。"),
        'm03': ("Agreeable.", "颇合心意。"), 'm04': ("Exceptional. I am grateful.", "非同一般。我很感激。")},
 MON={
 '1_02': (("The cold does not reach me.", "寒冷侵不到我。"), ("My Heart Core burns the same in winter. You\nmay stand close, if you are cold.", "我的心核在冬天也一样燃烧。\n您若觉得冷，可以站近一些。"), ("I am told it is warm. I cannot judge.", "听说很暖和。我无从判断。")),
 '1_03': (("My lady seems pleased.", "大人似乎很愉快。"), ("The arena season nears. Lady Iliana enjoys\nit, so I am content.", "斗技场的时节近了。伊莉亚娜大人喜欢，\n所以我也满足。"), ("Her happiness is the only measure I keep.", "她的喜悦是我唯一的尺度。")),
 '1_04': (("Petals in my joints.", "花瓣卡进关节了。"), ("Spring is inconvenient. Still, my lady laughed\nwhen she saw me.", "春天很不方便。不过大人看到我时笑了。"), ("I may let it happen again.", "我也许会让它再发生一次。")),
 '1_05': (("Do you require practice?", "您需要练习吗？"), ("I can serve as a target. Dark magic leaves no\nlasting mark on me.", "我可以当靶子。\n暗魔法不会在我身上留下痕迹。"), ("Do not hold back. I will not.", "请不要手下留情。我也不会。")),
 '1_06': (("I run hot in summer.", "夏天我会过热。"), ("Please keep a small distance. I would not\nwish to scorch you.", "请保持一点距离。\n我不想烫到您。"), ("My lady finds it amusing. I do not.", "大人觉得有趣。我不觉得。")),
 '1_07': (("The crowd is loud.", "观众很吵。"), ("I fought here once before my lady's eyes. I\nwill not fail her so again.", "我曾在大人眼前于此战斗。\n我不会再那样让她失望。"), ("That shame keeps my fire steady.", "那份耻辱让我的火焰保持稳定。")),
 '1_08': (("The night is clear.", "夜色清朗。"), ("Where I was made, we mapped every star. None\nof them was worth serving.", "在我被制造的地方，我们测绘了每一颗星。\n没有一颗值得侍奉。"), ("Then I came here, and met her.", "后来我来到这里，遇见了她。")),
 '1_09': (("Harvest time.", "收获时节。"), ("People gather what they have grown. I\nunderstand the satisfaction, I think.", "人们收获自己种下的东西。\n我想我能理解那种满足。"), ("I have tended one devotion a long while.", "我也长久地照料着一份忠诚。")),
 '1_10': (("The city is tense.", "城里气氛紧张。"), ("If trouble comes, I will stand between it\nand my lady.", "若有变故，我会挡在它与大人之间。"), ("And, I suppose, between it and you.", "我想，也会挡在它与您之间。")),
 '1_11': (("I do not sleep.", "我不睡觉。"), ("The long nights are quiet. I listen to my\nHeart Core and think of what I owe.", "长夜很安静。我听着心核的声音，\n想着自己亏欠的一切。"), ("You may sit, if the ticking does not\ntrouble you.", "若您不介意滴答声，可以坐下。")),
 '1_12': (("One year complete.", "满一年了。"), ("I have recorded each day at your side. The\nrecord is... agreeable.", "我记录了在您身边的每一天。\n这份记录……令人满意。"), ("I would like to continue it.", "我希望能继续记下去。")),
 '2_01': (("The world is altered.", "世界改变了。"), ("My makers predicted many ends. They did not\npredict this one.", "制造我的人预言过许多终结。\n却没有预言到这一种。"), ("I find I am glad they were wrong.", "我发现自己很高兴他们错了。")),
 '2_02': (("Stay behind me.", "请待在我身后。"), ("The dark answers to my magic. Better that\nit strike me than you.", "黑暗会回应我的魔法。\n它打在我身上，总比打在您身上好。"), ("I can be repaired.", "我是可以修理的。")),
 '2_03': (("You are worn down.", "您消耗过度了。"), ("Even a furnace must be banked at night.\nPlease rest.", "熔炉到了夜里也要封火。\n请休息。"), ("I will keep watch. It costs me nothing.", "我来守夜。这对我毫无负担。")),
 '2_04': (("The end approaches.", "终点近了。"), ("I once begged only to live out my days in\npeace. I ask for more now.", "我曾只求平静地度过余生。\n如今我想要的更多了。"), ("I ask that we all see what comes after.", "我希望我们都能看到之后的光景。")),
 '3_02': (("Five winters.", "五个冬天。"), ("My Heart Core still turns. My lady saw to\nits mending herself.", "我的心核仍在转动。\n是大人亲自修好的。"), ("I do not deserve it. I accept it anyway.", "我受之有愧。但我还是接受了。")),
 '3_03': (("The thaw again.", "又解冻了。"), ("You have changed in five years. I have only\nbeen polished.", "五年里您变了。\n我只是被擦亮了一些。"), ("Still, I believe I am not the same.", "不过，我相信自己也不一样了。")),
 '3_04': (("Petals. Again.", "花瓣。又来了。"), ("I no longer remove them at once. My lady\nsays they suit me.", "我不再立刻把它们清掉了。\n大人说它们很适合我。"), ("I have decided she is correct.", "我认定她说得对。")),
 '3_05': (("Shall we train?", "要训练吗？"), ("Your form has improved. I say so as one who\nremembers every earlier attempt.", "您的架势进步了。\n我记得您之前的每一次尝试，所以敢这么说。"), ("Each one. In detail.", "每一次。巨细无遗。")),
 '3_06': (("Nearly there.", "快到了。"), ("When it is done, I would like to see my lady\nsmile without scheming.", "等一切结束，我想看大人露出\n不带算计的笑容。"), ("Help me arrange it. Please.", "请帮我促成此事。拜托了。")),
 })
log = []
for lang, li in (('USen', 0), ('CNzh', 1)):
    d = G + f'Msg/{lang}/'
    def run(fn, items, spk=None):
        M, _ = msbtx.load(d + fn); n0 = len(M.labels)
        for lab, txt, like in items: put(M, lab, txt, like, spk)
        open(d + fn, 'wb').write(C.compress(M.encode())); log.append((lang, fn, len(M.labels) - n0))
    run('Skill.msbt.zst', [(l, t[li], 'MSID_H_FW_UCls_Lon' if '_H_' in l else 'MSID_FW_UCls_Lon') for l, t in SK_T.items()])
    run('Item.msbt.zst', [(l, t[li], 'MIID_H_FW_QiCirc' if '_H_' in l else 'MIID_FW_QiCirc') for l, t in IT_T.items()])
    for idn, c in CH.items():
        spk = c['spk']; it = []
        for m in ('m01', 'm02', 'm03', 'm04'):
            it.append((f'MID_LGV_Scout_{idn}_{m}', '<TH>', f'MID_LGV_Scout_Cas_{m}'))
            for k, t in c['SCOUT'].items():
                if k.startswith(m): it.append((f'MID_LGV_Scout_{idn}_{k}', t[li], f'MID_LGV_Scout_Cas_{k}'))
        run('Scout.msbt.zst', it, spk)
        run('ScoutInfo.msbt.zst', [(f'MID_ScoutInfo_Characteristic_{idn}', c['INFO'][li], 'MID_ScoutInfo_Characteristic_Cas')], spk)
        it = []
        for kind, t in c['GIFT'].items():
            b = f'MID_GiftReaction_Gratitude_{kind}_%s_m01'
            it += [(b % idn, '<TH>', b % 'Cas'), (b % idn + '_001', t[li], b % 'Cas' + '_001')]
        run('GiftReaction.msbt.zst', it, spk)
        run('Meal.msbt.zst', [(f'MID_SV_Meal_{idn}_{k}', t[li], f'MID_SV_Meal_Cas_{k}') for k, t in c['MEAL'].items()], spk)
        run('LikesDislikes.msbt.zst', [(f'MID_Likes_{idn}_{k}', t[li], f'MID_Likes_Cas_{k}') for k, t in c['LIKES'].items()], spk)
        for pm, (bal, l1, l2) in c['MON'].items():
            part, mm = pm.split('_'); b = f'_{part}_M{mm}_%s_m01'
            run(f'LG_{part}_M{mm}.msbt.zst', [('MID_LGA' + b % idn, '<BLN>' + bal[li], 'MID_LGA' + b % 'Cas'),
                                              ('MID_LGV' + b % idn, '<TH>', 'MID_LGV' + b % 'Cas'),
                                              ('MID_LGV' + b % idn + '_001', l1[li], 'MID_LGV' + b % 'Cas' + '_001'),
                                              ('MID_LGV' + b % idn + '_002', l2[li], 'MID_LGV' + b % 'Cas' + '_002')], spk)
# length checks
bad = []
for l, t in list(SK_T.items()) + list(IT_T.items()):
    for li, mx in ((0, 55), (1, 24)):
        if any(len(x) > mx for x in t[li].split('\n')) and '_H_' in l: bad.append((l, li, max(len(x) for x in t[li].split('\n'))))
for idn, c in CH.items():
    for grp in ('SCOUT', 'GIFT', 'MEAL', 'LIKES'):
        for k, t in c[grp].items():
            if any(len(x) > 52 for x in t[0].split('\n')) or any(len(x) > 24 for x in t[1].split('\n')): bad.append((idn, grp, k, [len(x) for x in t[0].split('\n')], [len(x) for x in t[1].split('\n')]))
    for k, tr in c['MON'].items():
        for q, t in enumerate(tr):
            if any(len(x) > 52 for x in t[0].split('\n')) or any(len(x) > 24 for x in t[1].split('\n')): bad.append((idn, k, q, [len(x) for x in t[0].split('\n')], [len(x) for x in t[1].split('\n')]))
print(sum(x[2] for x in log), 'entries added;', len(log), 'file writes'); print('long lines:', bad)
