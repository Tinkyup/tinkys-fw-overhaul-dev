"""Texts of unit_gaps.py: waiting lines of Hong Hua, Nathan and Creek, month chats of Nathan, Creek and Lind, and the reaction clip
(PartVoice) of every line that had no voice at all. Format of the lines: English | Chinese | PartVoice number."""
import re, zstandard
import msbtx
from lind_text import put
from nomved_text import attr, wrap, FACE
from nomved_voice import index
SCRIPT = """
[Kou Gmap_Wait]
Another campfire. I have lost count of them.|又是一处篝火。我已数不清是第几处了。|40
Walk ahead. I will keep up.|先走吧，我跟得上。|36
The wind carries old songs, if you listen.|静下心来听，风里有古老的歌。|17
Rest while you can. I will keep watch.|趁现在歇一歇吧，我来守夜。|37
[Nat Gmap_Wait]
My legs want a longer march than this.|这点路程，还不够我活动腿脚。|22
Any game in these woods? Just asking.|这林子里有没有猎物？我就随便问问。|36
Eat well. An empty stomach loses battles.|吃饱些。饿着肚子可打不了胜仗。|37
I'll take the first watch. Go on, sleep.|第一班岗我来站。快去睡吧。|28
[Hri Gmap_Wait]
Not a bad road. I've walked far worse.|这条路不差，更难走的我都走过。|37
Somebody has to scout ahead. I'll go.|总得有人去前面探路。我去吧。|28
{NAT} snores. You've been warned.|{NAT}打呼噜。我可提醒过你了。|16
A quiet day is a good day.|平安无事就是好日子。|18
[Nat LG_1_M12]
The finals already?|已经到决赛了？|49
The Games are all but decided. I've seen more fine fighting here than in ten years of drills.|大会就快分出胜负了。在这里看到的精彩比试，比我操练十年见过的还多。|19
If they call me home tomorrow, I'll go with stories enough for the whole garrison.|就算明天便要被召回去，我也有讲不完的故事带给营里的弟兄了。|0
[Hri LG_1_M12]
A year well spent.|这一年没有白过。|49
The finals are close. I half expected to be bored of the capital by now, but I'm not.|决赛将近了。本以为到这时候早该看腻帝都，结果并没有。|17
There's always one more street I haven't walked. Care to join me for the next one?|总有还没走过的街巷。下一条，要不要一起去逛逛？|0
[Nat LG_2_M01]
War, then.|终究还是开战了。|49
So it's come to war. Arago's banners are out there somewhere, and I'm not standing under them.|仗还是打起来了。亚拉功的旗帜就在战场某处，而我却不在旗下。|14
I chose this side, and I won't waver in a fight. But give me a moment before the next march.|既然选了这一边，战场上我便不会动摇。只是下次出征前，让我静一静。|0
[Hri LG_2_M01]
Old friends, other side.|昔日同袍，今日之敌。|49
Some of the knights marching against us learned the sword beside me. I know their names.|来攻打我们的骑士之中，有些曾与我一同学剑。他们的名字，我都记得。|14
I won't ask you to go easy. Just let me be the one to call on them to yield first.|我不会求你手下留情。只是，请让我先劝他们一句投降。|0
[Lin LG_2_M01]
The empire marches.|帝国出兵了。|49
I know how this army moves. I drilled half of its officers myself.|这支军队如何行动，我一清二楚。其中一半的军官都是我亲手操练的。|17
They will come at dawn, from the high ground. Be awake.|他们会在拂晓时分自高处攻来。别睡过头了。|0
[Nat LG_2_M02]
No beast did this.|这不是野兽干的。|49
I went to look over the burned villages. No beast leaves a place like that.|我去看了被烧毁的村子。再凶猛的野兽，也做不出那种事。|12
Put me at the front. If someone must take the first blow, I'd rather it be me.|把我排在最前面吧。若总得有人挡下第一击，那就让我来。|0
[Hri LG_2_M02]
I was a commoner once.|我也曾是平民。|49
The people on the road ask me for bread, not for victory. I remember that feeling well.|路上的百姓向我讨的是面包，不是胜利。那种滋味，我记得很清楚。|14
I gave them my share. Don't tell {NAT}, or he'll give away his as well.|我把自己那份分给他们了。别告诉{NAT}，不然他会把他的也送出去。|0
[Lin LG_2_M02]
Too quiet.|太安静了。|49
The dungeon was quiet, too. I had years to learn what silence sounds like before it breaks.|地牢里也很安静。那些年里，我学会了分辨寂静被打破之前的声响。|18
Double the watch tonight. If I am wrong, you lose an hour of sleep. Nothing more.|今晚加派一倍的岗哨。若是我错了，你不过少睡一个时辰。|0
[Nat LG_2_M03]
{HRI} is too quiet.|{HRI}太安静了。|49
{HRI} hasn't cracked a joke in three days. That worries me more than the enemy does.|{HRI}已经三天没说过一句玩笑话了。比起敌人，这更让我担心。|18
I'll drag him out hunting. He complains the whole way, but he always comes back smiling.|我拉他去打猎好了。他一路都会抱怨，但回来时总是笑着的。|0
[Lin LG_2_M03]
They greet me now.|他们会向我问好了。|49
Your soldiers no longer reach for their blades when I walk past. They ought to.|你的士兵见我走过，已经不再去摸剑了。他们本该警惕些的。|40
Still... it is not unpleasant, being greeted in the morning.|不过……清早有人向我问好，倒也不坏。|0
[Lin LG_2_M04]
One last campaign.|最后一战。|49
I have served one master and outlived the service. I will not swear another oath.|我曾侍奉过一位主君，也活到了那份侍奉终结之后。我不会再立下誓言。|17
But I will see this through to the end beside you. Take that for what it is worth.|但我会在你身旁见证到最后。这话值几分，由你自己掂量。|0
"""
CALL = {'NAT': ('Nathan', 'MPID_Nathan'), 'HRI': ('Creek', 'MPID_Hrih')}
SPEAKER = {'Kou': 'コウカ', 'Nat': 'ネイサン', 'Hri': 'キリーク', 'Lin': 'リンド'}
# lines without a voice: the clip most of the pack's other units use for the same line
CLIP = [('LevelUp_Max', 16), ('LevelUp_Min', 26), ('Skill_LevelUp_Max', 19), ('Skill_LevelUp', (28, 38, 11)), ('LevelUp', (11, 22, 16)), ('ClassChange', (11, 16, 22)),
        ('ArenaTrain', {'m01': 17, 'm02': 37, 'm03': 11, 'm04': 16, 'm05': 20, 'm06': 26}), ('Meal', {'m01_01': 11, 'm01_02': 16, 'm02_01': 17, 'm02_02': 37, 'm03_01': 26, 'm03_02': 18}),
        ('Serve', {'m01_01': 17, 'm01_02': 11, 'm01_03': 37, 'm01_04': 16, 'm01_05': 26, 'm01_06': 18, 'm02': 19, 'm03': 37, 'm04': 20, 'm05': 26}),
        ('StageAct', {'m01': 11, 'm02': 16, 'm03': 17, 'm04': 26}), ('StageWatch', {'m01': 11, 'm02': 17, 'm03': 26}),
        ('Thermae', {'m01_01': 11, 'm01_02': 17, 'm01_03': 37, 'm02': 16, 'm03': 18}), ('Explore_BAD', 40), ('Explore_GOOD', 16), ('Explore_PERFECT', 11),
        ('Fix_Normal', {'m01': 37, 'm02': 17, 'm03': 16, 'm04': 18, 'm05': 16}), ('Banquet', {'m01': 37, 'm02': 18, 'm03': 38}),
        ('Condition01', 40), ('Condition02', 17), ('Condition03', 17), ('Condition04', 37), ('Condition05', 29), ('Condition06', 26), ('Condition07', 18), ('Condition08', 17), ('DIE', 23), ('RETREAT', 14)]
LIKE = ((11, 16, 19, 20, 21, 28, 38, 36), (17, 18, 37, 36, 38), (40, 26, 27, 29, 39, 14, 23, 12, 13, 24))
FILES = 'Levelup Classchange Die Arena_Train Meal Serve Stage_Act Stage_Watch Thermae Gmap_Explore Gmap_Wait'.split()
UNITS = 'Kou Tro Fot Ish Mna Sol Jun Mar Smi Cla Car Aur Cen Asw Cle Mys Nat Hri Ann Gra Kra Tah Cas Lon Cir Che Shi Hyo Gan Gil Day Lec Orp Lyr Lin'.split()
ANNA = ['MID_SV_ArenaTrain_Ann_m0%d_01' % n for n in range(1, 7)] + ['MID_SV_Serve_Ann_m0%d_01' % n for n in (4, 5)]      # recordings of 1.2, see unit_gaps_voice.py

def clip(label, have):
    """the reaction number of a line, from those the unit has"""
    v = next(v for k, v in CLIP if k in label)
    if isinstance(v, tuple): v = v[int(label[-2:])]
    if isinstance(v, dict): v = next(x for k, x in v.items() if '_%s' % k in label)
    if v in have: return v
    near = next(g for g in LIKE if v in g or g is LIKE[-1])
    return next(x for x in (*near, *LIKE[1], *LIKE[0]) if x in have)

def blocks():
    out = {}
    for s in SCRIPT.strip().splitlines():
        if s.startswith('['): head = tuple(s[1:-1].split()); out[head] = []; continue
        en, cn, v = s.split('|'); assert not re.search('[a-zA-Z]', re.sub('{.*?}', '', cn)), cn
        out[head].append((en, cn, int(v)))
    return out

def write(romfs, stage, names):
    """names: {MPID label: Chinese name}. Returns {file: labels added or given a clip}"""
    enc = zstandard.ZstdCompressor(level=19); done = {}; text = blocks()
    have = {c: {int(k[-2:]) for k in index(romfs / 'Sound/V_EN.bin') if re.match(r'V_EN_PTV_%s0_\d\d$' % c, k)} for c in UNITS}
    known = index(romfs / 'Sound/V_EN.bin')
    for li, lang in enumerate(('USen', 'CNzh')):
        sub = lambda t: re.sub('{(...)}', lambda x: CALL[x[1]][0] if not li else names[CALL[x[1]][1]], t)
        for fn in sorted({f for _, f in text} | set(FILES) | set('GiftReaction Gmap_CaptureAnimal LG_1_M07 LG_3_M02 Scout'.split())):
            m, _ = msbtx.load(str(stage('Msg/%s/%s.msbt.zst' % (lang, fn)))); new = done.setdefault((lang, fn), [])
            for code, lines in [(c, v) for (c, f), v in text.items() if f == fn]:
                if fn == 'Gmap_Wait': entries = [('MID_Gmap_Fix_Normal_%s_m0%d_001' % (code, n + 1), 'MID_Gmap_Fix_Normal_Asw_m0%d_001' % (n + 1), x) for n, x in enumerate(lines)]
                else:
                    a, b = 'MID_LGA_%s_%s_m01' % (fn[3:], code), 'MID_LGV_%s_%s_m01' % (fn[3:], code); like = lambda k: k.replace('_%s_' % code, '_Asw_')
                    entries = [(a, like(a), ('<BLN>' + lines[0][0], '<BLN>' + lines[0][1], lines[0][2])), (b, like(b), ('<TH>', '<TH>', 0))]
                    entries += [('%s_00%d' % (b, n), like('%s_00%d' % (b, n)), x) for n, x in enumerate(lines[1:], 1)]
                for label, src, x in entries:
                    data = wrap(sub(x[li]), li, fn).encode() + b'\0'; assert len(data.split(b'\n')) <= 3, label
                    if label in m.labels:
                        j = m.labels[label]; assert not m.texts[j].strip(b'\0'), label; m.texts[j] = data; m.atr_recs[j] = bytearray(m.atr_recs[m.labels[src]])
                    else: m.add(label, data, src); j = m.labels[label]
                    if m.aocm is not None: m.aocm[j] = 255
                    for n in (14, 15): assert not attr(m, j, n), label
                    if attr(m, j, 3): put(m, j, 3, SPEAKER[code]); m.atr_recs[j][53] = x[2]
                    else: assert x[2] in (0, 49), label
                    if fn.startswith('LG_') and '_LGV_' in label and data != b'<TH>\0': put(m, j, 6, FACE.get(x[2], ''))
                    if attr(m, j, 7): put(m, j, 7, '拠点_会話開始(アクセス先, ,\u3000EmoTalkMiddleStart)')
                    new.append(label)
            if fn in FILES:
                for label, j in sorted(m.labels.items()):
                    c = re.match(r'MID_\w+?_(%s)0?_(?:m\d\d_)?\d+$' % '|'.join(UNITS), label)
                    if not c or label in ANNA or label.startswith('MID_EV') or re.search('_(?!Max|Min)[A-Z][a-z]{2}_%s' % c[1], label) or 'CaptureAnimal' in label or m.atr_recs[j][53] or attr(m, j, 14) or attr(m, j, 15): continue
                    if not m.texts[j].strip(b'\0') or m.texts[j].startswith(b'<TH>'): continue
                    if 'V_EN_' + label in known and c[1] not in ('Cle', 'Mys', 'Gra'): continue      # has a recording
                    m.atr_recs[j][53] = clip(label, have[c[1]]); new.append(label)
            q = [(l, j) for l, j in sorted(m.labels.items()) for c in [re.search('_(Hyo|Gan|Day|Lec)_', l)] if c and 0 < m.atr_recs[j][53] <= 40 and m.atr_recs[j][53] not in have[c[1]]
                 and not attr(m, j, 14) and not attr(m, j, 15) and 'V_EN_' + l not in known]
            for label, j in q:      # a reaction number the unit has no recording for: the nearest one they have
                v = m.atr_recs[j][53]; h = have[re.search('_(Hyo|Gan|Day|Lec)_', label)[1]]
                near = next((g for g in LIKE if v in g), LIKE[1]); m.atr_recs[j][53] = next(x for x in (*near, *LIKE[1], *LIKE[0]) if x in h); new.append(label)
            if new: (romfs / ('Msg/%s/%s.msbt.zst' % (lang, fn))).write_bytes(enc.compress(m.encode()))
    return done
