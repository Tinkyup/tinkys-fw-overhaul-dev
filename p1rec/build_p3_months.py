"""Part 3 monthly hub lines (LG_3_Mxx) for added units that had none or blank ones:
Klapka (M02-M04 missing), Tahonia, Aswan (M02-M03 missing), Gladius (M02-M03 missing, M04-M06 blank in the game).
Unvoiced, like these units' own Part 3 lines. Reads and rewrites the mod's own LG_3 files (USen + CNzh)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
SPK = {'Kra': 'クラプカ', 'Tah': 'タホウニア', 'Asw': 'アスワン', 'Gra': 'グラディウス'}
MOT = ['PoseHandWaistStart', 'EmoProudStart', 'EmoTalkActionM1']
# (balloon, [(line, expression), ...]) ; text = (en, cn)
Q = {
'Kra': {
 '02': (("Cold steel, cold wind.", "冷钢配寒风。"),
        [(("This northern chill is nothing next to a Mosan\nwinter. My old joints still complain, mind you.", "这北方的寒意比起莫萨的冬天不算什么。\n不过我这把老骨头还是会抱怨。"), '通常'),
         (("A warm cup of something strong, and I'll be\nready to march.", "来一杯烈酒暖暖身子，\n我就能出发行军了。"), 'ニコ')]),
 '03': (("Drilling the recruits.", "在操练新兵。"),
        [(("Your people fight bravely, Promised One.\nTheir discipline, though... needs work.", "约定之人，你的人作战很英勇。\n不过纪律嘛……还有待加强。"), '真剣'),
         (("Leave them to me for a week. You won't\nrecognize them.", "交给我一周。\n保证你认不出他们来。"), '企み')]),
 '04': (("The gods again...", "又是神明……"),
        [(("I watched one of your gods heal a whole squad\ntoday. I'll admit it was something to see.", "今天我看到你们的一位神明治好了整支小队。\n我承认，那场面确实了不起。"), '通常'),
         (("Don't tell my king I said that.", "别告诉我的国王我说过这话。"), 'ニコ')]),
},
'Tah': {
 '02': (("Care for a lesson?", "要上一课吗？"),
        [(("Morning drills keep the body honest. The Python\nTechnique doesn't forgive laziness.", "晨练让身体不会说谎。\n蟒蛇之技可容不得半点懒惰。"), '真剣'),
         (("Join me sometime. I promise I'll only half break\nyour arm.", "找时间一起练吧。\n我保证只把你的胳膊折一半。"), '企み')]),
 '03': (("Something smells good.", "好香啊。"),
        [(("I've been trading recipes with the cooks.\nNysiadean spices go surprisingly well with fish.", "我在和厨师们交换食谱。\n尼西亚德斯的香料配鱼出乎意料地好。"), '喜び同意'),
         (("Come by the kitchen later. You look like you\nneed a proper meal.", "待会儿来厨房吧。\n你看起来需要好好吃一顿。"), 'ニコ')]),
},
'Asw': {
 '02': (("Steady hands, steady heart.", "手稳，心也稳。"),
        [(("I've been practicing at the range every morning.\nEach arrow flies a little truer than the last.", "我每天早上都去靶场练习。\n每一箭都比上一箭更准一点。"), '同意'),
         (("If it lets me protect even one more person,\nit's worth the blisters.", "只要能多保护一个人，\n磨出水泡也值得。"), '喜び')]),
 '03': (("A game of chess?", "下盘棋吗？"),
        [(("The commanders here play a fierce game of\nchess. I lost three times last night.", "这里的指挥官们棋下得可凶了。\n昨晚我输了三盘。"), '喜び同意'),
         (("Next time I'll win. Probably. Ahaha.", "下次我会赢的。大概吧。啊哈哈。"), '喜び')]),
},
'Gra': {
 '02': (("Blade's sharp.", "剑很锋利。"),
        [(("Keep your sword clean and your guard up. That's\nall the wisdom an old soldier has.", "剑要擦干净，防守要做好。\n老兵的智慧也就这么多。"), '通常'),
         (("Well, that and never turn down a free drink.", "哦，还有，别拒绝免费的酒。"), 'ニコ')]),
 '03': (("Spring, at last.", "春天终于来了。"),
        [(("The snow is melting off the passes. The enemy\nwill be on the move soon.", "山口的雪在融化。\n敌人很快就会行动了。"), '真剣'),
         (("Good. I'd rather face them than sit around\nwaiting.", "很好。比起坐着干等，\n我宁愿去面对他们。"), '同意')]),
 '04': (("Up for a match?", "来比一场？"),
        [(("A few rounds in the yard would do us both good.", "去院子里过几招，对我们俩都有好处。"), '期待'),
         (("Wooden swords, of course. ...Mostly wooden.", "当然是用木剑。……大部分是木剑。"), '企み'),
         (("Don't look at me like that. It builds character.", "别那样看着我。这能磨练性格。"), 'ニコ')]),
 '05': (("Hot day for armor.", "穿铠甲太热了。"),
        [(("This heat makes a breastplate feel like an oven.", "这暑气让胸甲热得像烤炉。"), '通常'),
         (("Still, I'd rather sweat than bleed. Remember\nthat before you shed your armor.", "不过，流汗总比流血好。\n想脱铠甲之前记住这一点。"), '真剣'),
         (("And drink plenty of water. Ale doesn't count.\nSadly.", "还有多喝水。麦酒不算。\n可惜。"), 'ニコ')]),
 '06': (("We're close now.", "就快到了。"),
        [(("I can feel it in my bones. The final battle\nisn't far off.", "我骨子里感觉得到。\n最终决战不远了。"), '真剣'),
         (("I've fought under many banners. This is the\nfirst one I'd die for.", "我曾在许多旗帜下战斗过。\n这是第一面我愿意为之赴死的。"), '通常'),
         (("But let's both try not to, eh?", "不过我们俩都尽量别死，好吗？"), '喜び同意')]),
},
}

def add_str(M, s):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + s.encode() + b'\x00'; return off
def setf(M, i, n, val): struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], add_str(M, val))
def clear(M, i):
    for n in range(len(M.atr_pos)): setf(M, i, n, '')

C = zstandard.ZstdCompressor(level=19)
log = []
for lang, li in (('USen', 0), ('CNzh', 1)):
    d = f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    for mm in ('02', '03', '04', '05', '06'):
        fn = f'LG_3_M{mm}.msbt.zst'; M, _ = msbtx.load(d + fn)
        T = f'_3_M{mm}_Cen_m01'
        for c in Q:
            if mm not in Q[c]: continue
            bal, lines = Q[c][mm]; base = f'_3_M{mm}_{c}_m01'
            def put(label, text, like):
                if label in M.labels:
                    i = M.labels[label]; M.texts[i] = text
                else:
                    M.add(label, text, like); i = M.labels[label]
                clear(M, i); return i
            i = put('MID_LGA' + base, ('<BLN>' + bal[li] + '\x00').encode(), 'MID_LGA' + T); setf(M, i, 3, SPK[c])
            put('MID_LGV' + base, b'<TH>\x00', 'MID_LGV' + T)
            for k, (txt, ex) in enumerate(lines, 1):
                i = put('MID_LGV' + base + '_%03d' % k, (txt[li] + '\x00').encode(), 'MID_LGV' + T + '_001')
                setf(M, i, 3, SPK[c]); setf(M, i, 6, ex)
                if k == 1: setf(M, i, 7, '拠点_会話開始(アクセス先, ,　%s)' % MOT[int(mm) % 3])
            # a leftover blank line in the game's own (empty) entry would show as an empty box: give it no text
            k = len(lines) + 1
            while 'MID_LGV' + base + '_%03d' % k in M.labels:
                raise SystemExit('extra blank line %s %s' % (fn, base + '_%03d' % k))
            log.append((lang, mm, c, len(lines)))
        open(d + fn, 'wb').write(C.compress(M.encode()))
print(log)
