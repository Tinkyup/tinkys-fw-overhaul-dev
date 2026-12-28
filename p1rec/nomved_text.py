"""Nomved's own lines, USen and CNzh (owner 2026-12-28: "Add nomved as a recruitable unit ... every area a recruitable character should
have is covered (combat, hub life, etc)"). Used by nomved_data.py.
Format: English | Chinese | PartVoice number (the short reactions Nom0_01 to Nom0_40 that the game already has; 0 = none).
The lines of a section follow the sorted labels of Shenlo (Shi) without the <TH> headers. The new entries copy Lind's (Lin) entry of the
same label, or Shenlo's where Lind has none (LG_1, LG_2, three camp lines)."""
import re, struct, textwrap, zstandard
import msbtx
from lind_text import put
NAME = 'ノムヴェデ'
bird_answers = 'Nod Tilt Gaze LookAbout Sky SingSoft Intimidate Preen Spread Closer'.split()
SCRIPT = """
[Scout]
Welcome. I am Nomved. I look after this temple in the divine Credna's name.|欢迎。我是诺姆维迪，以柯雷尔之名照看这座神殿。|1
Lately, most prayers I hear are for those who fight. Your name was among them.|近来听到的祈祷，多半是为了征战之人。其中也有你的名字。|17
Praying is not all I can do. If you have need of a healer, I would come with you.|我能做的并非只有祈祷。若你需要会疗伤的人，我愿与你同行。|36
Then it is settled. The others here will keep the lamps lit until I return.|那便说定了。我回来之前，这里的灯火自有其他祭司照看。|28
May you never need me. But should you, call, and I will come.|但愿你用不上我。但若有需要，喊我一声，我便会来。|22
I understand. The doors of this temple are always open to you.|我明白了。这座神殿的大门始终为你敞开。|29
You are here to pray? Please, take your time.|你是来祈祷的吗？请慢慢来。|34
I cannot leave my post for a stranger. Let the city hear of your deeds first.|我不能为素昧平生之人离开职守。先让这座城市听闻你的事迹吧。|29
[ScoutInfo]
A high priest of Credna's temple. Heals allies with white magic and shields those nearby.|柯雷尔神殿的大祭司。以白魔法治疗同伴，守护身边之人。|0
[GiftReaction]
You remembered my birthday? I am honored. Truly.|你记得我的生辰？真是荣幸之至。|21
You are kind, but I should not take this.|心意我领了，但这个我不便收下。|29
Ah, this is a rare thing. I will treasure it.|啊，这可是难得之物。我会好好珍惜。|18
Thank you. May your kindness be returned to you.|谢谢你。愿这份善意也回到你身边。|20
[Meal]
A quiet meal and good company. I could ask for nothing more.|安静的一餐，有良伴相陪。我别无所求了。|11
I must ask the kitchen how this was made.|我得去厨房请教一下这道菜的做法。|18
Let us give thanks before we eat.|用餐之前，先献上感谢吧。|7
Eat slowly. There is no hurry.|慢慢吃，不用着急。|36
This is... quite a challenge.|这可真是……相当大的考验。|26
I will finish it. Someone took the trouble to cook.|我会吃完的。毕竟是别人费心做的。|17
[LikesDislikes]
Forgive me. I will pass.|抱歉，这个就免了。|29
This will do nicely.|这样就很好。|28
I am rather fond of this.|这个我颇为喜欢。|11
May I trouble you for another helping?|可否再给我添一份？|30
I fear I would only be in the way.|恐怕我只会碍事。|26
I will do what I can.|我会尽力而为。|22
This is familiar work.|这是我做惯了的事。|28
I would gladly do this every day.|这件事，我每天做都乐意。|11
[Levelup]
I have done all I could ask of myself.|我已做到了能做的一切。|18
Some lessons take longer than others.|有些功课，总要多花些时日。|17
Patience has its rewards.|耐心终有回报。|11
I can protect a few more now.|如今我能多护住几个人了。|22
My hands are steadier than before.|我的手比从前更稳了。|16
There is nothing more I can learn of this.|此道我已无可再学。|18
I have something new to teach the young priests.|又有新的东西可以教给年轻祭司了。|11
I will put this to good use.|我会好好运用它。|28
So that is how it is done.|原来是这样做的。|17
[Classchange]
New robes. My duty is the same.|换了新装，职责依旧。|22
I hope the others still recognize me.|但愿大家还认得出我。|16
It will take some getting used to.|还得花些时间适应。|17
[Roster]
Sweets, quiet talks|甜食、静静交谈|0
Copying scripture|抄写经文|0
Tea, old books|茶、古书|0
High priest|大祭司|0
[Arena_Train]
I am no soldier, so please be patient with me.|我不是军人，还请多多包涵。|30
Do not hold back on my account.|不必因为是我就手下留情。|7
Watch your footing.|注意脚下。|36
Well struck. Again, if you please.|打得好。请再来一次。|19
That was a good lesson. Thank you.|受益匪浅，多谢指教。|20
I yield. Allow me a moment to catch my breath.|我认输。容我喘口气。|26
[Serve]
I will show you where everything is kept.|东西都放在哪里，我来告诉你。|36
This was my first duty as a young priest.|我年轻时刚当上祭司，做的便是这个。|16
Take your time. A temple is not cleaned in a day.|慢慢来。神殿不是一天就能打扫干净的。|7
Let me take the heavy side.|重的那头让我来。|28
I missed a corner. How careless of me.|漏了一个角落。是我大意了。|26
There. It already feels brighter in here.|好了。这里已经亮堂多了。|11
Splendid work. I could not have asked for better.|做得真好，再好不过了。|19
That is everything for today.|今天的事都做完了。|28
Thank you. You have been a great help.|谢谢你，帮了大忙。|20
We may need to do that part again.|那一处恐怕得重新来过。|26
[Gmap_Explore]
Nothing here, I am afraid.|很遗憾，这里什么也没有。|29
This should be of use to someone.|这个应该能派上用场。|28
What a fortunate find!|真是意外的收获！|18
[Gmap_Wait]
Drink some water before we go on.|继续赶路之前，先喝些水吧。|36
Mind the stones here. They are loose.|留意这里的石头，有些松动。|7
Stay close to me. I hear something.|别离我太远。我听见了动静。|7
If anyone is hurt, come to me first.|若有人受伤，先来找我。|7
The kettle will be ready soon.|水就快烧开了。|11
I was only resting my eyes.|我只是闭目养神。|16
It is good to hear everyone laughing.|能听见大家的笑声，真好。|11
You should sleep. I will be awake a while yet.|你该睡了。我还会醒一阵子。|36
[Gmap_CaptureAnimal]
It is gone. Perhaps that is for the best.|跑掉了。或许这样也好。|17
[System_Facility]
A quiet high priest who oversees a branch of Credna's temple.|掌管柯雷尔神殿分殿的沉稳大祭司。|0
[Thermae]
Ah. This eases the shoulders.|啊，肩膀都松快了。|11
I spend too many hours at my desk.|我伏案的时间实在太长了。|17
Close your eyes for a while. No one will mind.|闭上眼歇一会儿吧，没人会介意的。|36
I feel ten years younger.|感觉年轻了十岁。|18
That was pleasant. Shall we go?|真舒服。我们走吧？|28
[Stage_Act]
They are still clapping. What should I do with my hands?|掌声还没停。我的手该往哪儿放才好？|18
It is not so different from giving a sermon.|这和讲经倒也差不多。|11
I spoke clearly, at least.|至少我口齿还算清楚。|17
I have never forgotten a prayer. Lines are another matter.|祷文我从未忘过，台词却是另一回事。|14
[Stage_Watch]
I had to wipe my eyes. Did you see?|我忍不住擦了擦眼睛。你瞧见了吗？|18
A gentle story. I enjoyed it.|是个温柔的故事，我很喜欢。|11
I may have nodded off for a moment.|我方才好像打了个盹。|26
[Bird]
A visitor? Come in. All are welcome here.|有客人？进来吧。这里欢迎所有来客。|1
You came back. I saved you some seeds.|你又来了。我给你留了些种子。|11
Do you understand me? A nod will do.|你听得懂我说话吗？点点头就好。|7
How do you look at things you find strange? Like this?|遇到稀奇的东西，你会怎么看？歪着头看吗？|16
Let me see your eyes. Look right at me.|让我瞧瞧你的眼睛。直直地看着我。|17
Did you hear a noise? Take a look around.|你听见什么声音了吗？看看四周吧。|15
What fine weather. Look, there is not a cloud up there.|天气真好。你看，上面一朵云也没有。|18
Someone is praying in the next room. Sing for me, but softly.|隔壁有人在祈祷。为我唱支歌吧，要轻一些。|36
Suppose a cat came by. How would you scare it off?|要是来了只猫，你会怎么把它吓跑？|16
There is dust on your feathers. You will want to tidy them.|你的羽毛上沾了灰。该理一理了。|7
What handsome wings. Will you open them for me?|多漂亮的翅膀。能展开让我看看吗？|18
The seeds are here in my hand. Come closer.|种子就在我手心里。再靠近些。|11
Safe travels, little one.|一路平安，小家伙。|28
Come whenever you like. I am usually here.|随时都可以来。我多半都在。|11
[Die]
Forgive me... I can pray for you...no longer...|对不起……我再也不能……为你们祈祷了……|0
I can do no more here. Forgive me, I must withdraw.|我已无能为力。抱歉，我得先退下了。|0
[Ending]
After the war, Nomved returned to the temple and resumed his duties as high priest. He opened its halls to those who had lost their homes and turned no one away. In later years he was often seen sharing sweets with the children who came to pray.|战争结束后，诺姆维迪回到神殿，重新担起大祭司之责。他向失去家园的人敞开殿门，从未拒绝过任何一人。晚年时，人们常看见他把点心分给前来祈祷的孩子们。|0
[LG_1_M02]
Peace be with you.|愿你平安。|49
Many smiths come to this city hoping to earn a name. Some of them pray for steady hands.|许多铁匠来到这座城市，盼着打出名声。有人祈求双手能够沉稳。|7
I tell them to sleep well. It helps more often than they expect.|我劝他们好好睡一觉。这比他们想的更管用。|11
[LG_1_M03]
The Heroic Games...|大剑斗祭啊……|49
With so many warriors in Dagsion, the temples have run short of bandages.|鞑古席翁聚集了众多战士，各处神殿的绷带都不够用了。|17
If you have cloth to spare, bring it to us. We will wash it ourselves.|若有多余的布，就送来吧。我们会自己清洗。|36
[LG_1_M04]
Have you eaten?|吃过饭了吗？|49
Young people forget to eat when they are busy. I was no different.|年轻人一忙起来就忘了吃饭。我当年也是如此。|16
I keep a few sweets in my sleeve. Here. No one needs to know.|我袖子里总备着几块点心。来，别告诉别人。|11
[LG_1_M05]
A letter to write.|有封信要写。|49
Every temple of the divine Credna sends its records here to be copied.|各地的柯雷尔神殿都会把记录送来这里抄写。|7
My hand aches by evening. Still, I like knowing how everyone is doing.|到了傍晚手就酸了。不过，能知道大家过得如何，我很高兴。|11
[LG_1_M06]
A good day for tea.|正是喝茶的好日子。|49
A merchant gave me tea leaves from the east. They smell of rain.|有位商人送了我东方的茶叶，闻起来有雨水的气味。|18
Come by when you have time. Tea for one is a lonely thing.|有空就来坐坐吧。独自喝茶未免太冷清。|36
[LG_1_M07]
Quiet, for once.|难得清静。|49
When the crowds go to the arena, I can hear the lamps burning in here.|人们都去斗技场时，殿里连灯火燃烧的声音都听得见。|17
I do not mind the noise, though. A full temple means people still have hope.|不过我也不嫌吵。神殿里人多，说明大家还怀着希望。|11
[LG_1_M08]
You look tired.|你看起来累了。|49
You carry a great deal, and you rarely speak of it.|你肩上的担子很重，却很少对人说起。|17
If you ever wish to talk, I am good at listening. It is most of my work.|若想找人说说话，我很擅长倾听。这本就是我的工作。|36
[LG_1_M09]
About forgiveness.|说到宽恕……|49
People often ask me whether they can be forgiven. I never answer at once.|常有人问我，自己能否得到宽恕。我从不立刻回答。|17
I ask what they mean to do tomorrow. The answer is usually there.|我会问他们明天打算做什么。答案往往就在其中。|7
[LG_1_M10]
A cold wind today.|今天风很凉。|49
We are giving out blankets at the gate until nightfall.|天黑之前，我们会在门口分发毛毯。|7
Will you carry one bundle? My back is not what it was.|能帮我搬一捆吗？我的腰大不如前了。|30
[LG_1_M11]
Before you leave...|出发之前……|49
There is a custom of lighting a lamp for each traveler who sets out.|这里有个习俗，会为每一位启程的人点一盏灯。|7
I have lit one for you. Do come back and put it out yourself.|我为你点了一盏。请务必平安归来，亲手将它熄灭。|22
[LG_1_M12]
The year is ending.|一年将尽。|49
At the end of the year I read through all the names we have prayed for.|每到年末，我都会把一年来祈祷过的名字从头读一遍。|17
It takes me all night. I would not trade it for sleep.|要读上整整一夜。可我舍不得拿它去换一场觉。|11
[LG_2_M01]
So much smoke...|好多烟……|49
There are more wounded than beds. I have stopped counting the hours.|伤者比床铺还多。我已经不去数过了几个时辰。|14
Rest while you can. I will wake you if you are needed.|能歇就歇吧。需要你时，我会叫醒你。|36
[LG_2_M02]
A child asked me...|有个孩子问我……|49
A child asked me when the fighting would stop. I had no answer.|有个孩子问我，仗什么时候才能打完。我答不上来。|14
So we folded bandages together. It was better than silence.|于是我们一起叠了绷带。总好过沉默不语。|17
[LG_2_M03]
My staff is worn.|手杖磨旧了。|49
The grip of my staff has worn smooth this season.|这阵子，手杖的握柄都被磨光滑了。|17
That means many people went home on their own feet. I choose to see it so.|这说明有许多人靠自己的双脚走回了家。我愿意这样想。|22
[LG_2_M04]
Light a lamp with me.|陪我点盏灯吧。|49
Tomorrow will be hard. Tonight, let us light a lamp for those who are not here.|明天会很艰难。今晚，就为不在此处的人点一盏灯吧。|17
There. Now, let us go and look after those who are.|好了。现在，去照看还在这里的人吧。|22
[LG_3_M02]
Five years.|五年了。|49
People still come to pray in the same order. First the bakers, then the smiths.|来祈祷的人还是老样子。先是面包师，然后是铁匠。|16
It comforts me. Some things are stronger than war.|这让我很安心。有些东西，比战争更坚韧。|11
[LG_3_M03]
More gray hairs.|白发又多了。|49
One of the young priests counted my gray hairs and announced the number.|有个年轻祭司数了我的白发，还当众报了数。|26
I have asked for a recount.|我已要求重数一遍。|16
[LG_3_M04]
New voices.|新的声音。|49
The children who hid in our cellar are old enough to sing in the choir now.|当年躲在地窖里的孩子们，如今都能一起唱神歌了。|18
They are dreadfully out of tune. It is a fine sound.|他们唱得走调走得厉害。但真好听。|11
[LG_3_M05]
Your lamp is lit.|你的灯还亮着。|49
Do you remember the custom? A lamp for each traveler, until they return.|还记得那个习俗吗？为每位远行之人点一盏灯，直到他们归来。|7
Yours has burned through a great deal of oil.|你的那盏，可费了不少灯油。|16
[LG_3_M06]
One last prayer.|最后的祈祷。|49
I have prayed over many battles. I ask only that this be the last.|我为许多场战斗祈祷过。只求这是最后一场。|17
I will be right behind you. Go on ahead.|我就在你身后。放心往前走吧。|22
"""
SKILL = {
    'MSID_FW_Stillness': ('Stillness', '静谧'),
    'MSID_H_FW_Stillness': ("If unit's HP ≥ 50%, grants Res+10% and\nAvo+15.", '若自己的HP在50%以上，\n魔防+10%、回避+15。'),
    'MSID_FW_P_Stillness': ('Prestige Stillness', '荣耀·静谧'),
    'MSID_H_FW_P_Stillness': ('Grants Def+10%, Res+20%, and Avo+25.', '防守+10%、魔防+20%、回避+25。'),
    'MSID_FW_MercyRite': ('Rite of Mercy', '慈悲之仪'),
    'MSID_H_FW_MercyRite': ("When healing an ally with magic, also\nrestores 10% of that ally's max HP.", '使用魔法回复我方时，\n额外回复其HP上限的10%。'),
    'MSID_H_FW_MercyRitePlus': ("When healing an ally with magic, also\nrestores 20% of that ally's max HP.", '使用魔法回复我方时，\n额外回复其HP上限的20%。'),
    'MSID_FW_UCls_Nom': ("High Priest's Ward", '大祭司的庇佑'),
    'MSID_H_FW_UCls_Nom': ('[Wiseman/The Avatar] Grants Rng+1 to\nhealing magic. Grants Res+8% to allies\nwithin 2 spaces.', '【{JOBS}】\n回复魔法的射程+1。\n周围2格内的我方魔防+8%。')}
SWITCH = {71: ('Lind', '霖多'), 72: ('Nomved', '诺姆维迪')}
GIFTS = ('Nom_4353', 'Favorites: Eastern Tea Leaves\nDislikes: liquor', '最喜欢：东方顶级茶叶\n不喜欢：酒')
FACE = {1: 'ニコ', 11: 'ニコ', 16: 'ニコ', 19: 'ニコ', 20: 'ニコ', 28: 'ニコ', 18: '期待', 14: '悔恨'}

def attr(m, j, n):
    start = struct.unpack_from('<I', m.atr_recs[j], m.atr_pos[n])[0] - m._ob; tail = m.atr_tail if isinstance(m.atr_tail, (bytes, bytearray)) else bytes(m.atr_tail)
    return bytes(tail[start:tail.index(b'\0', start)]).decode()

def wrap(text, li, fn):
    if fn.startswith('LG_') and text.startswith('<BLN>'): return text
    en, cn = (29, 15) if fn == 'Roster' else (46, 22)
    if not li: return textwrap.fill(text, en, break_on_hyphens=False)
    out = ''
    while len(text) > cn:
        cut = max((i for i in range(cn // 2, cn + 1) if text[i - 1] in '，。？！；：' and text[i] not in '」”'), default=0)   # break at punctuation
        if not cut:
            cut = cn
            while text[cut] in '，。？！；：、…」”': cut -= 1
        out += text[:cut] + '\n'; text = text[cut:]
    return out + text

def blocks():
    out = {}
    for s in SCRIPT.strip().splitlines():
        if s.startswith('['): name = s[1:-1]; out[name] = []
        else:
            en, cn, v = s.split('|'); assert not re.search('[a-zA-Z]', cn), cn
            out[name].append((en, cn, int(v)))
    return out

def write_messages(stage):
    enc = zstandard.ZstdCompressor(level=19); made = {}
    text = blocks()
    for li, lang in enumerate(('USen', 'CNzh')):
        for fn in [*text, 'Skill', 'Achievement', 'System_Hub']:
            path = stage('Msg/%s/%s.msbt.zst' % (lang, fn)); m, _ = msbtx.load(str(path))
            new = made.setdefault((lang, fn), [])
            def entry(label, value, like):
                data = value.encode() + b'\0'
                if label in m.labels:
                    j = m.labels[label]; assert not m.texts[j].strip(b'\0'), (fn, label)       # only the game's blank entries are filled
                    m.texts[j] = data
                    m.atr_recs[j] = bytearray(m.atr_recs[m.labels[like]])
                else: m.add(label, data, like); j = m.labels[label]
                if m.aocm is not None: m.aocm[j] = 255
                new.append(label); return j
            if fn == 'Skill':
                sofia = m.texts[m.labels['MSID_H_FW_UCls_Sop']].decode()      # same two classes
                head = re.match('【(.*?)】', sofia).group(1) if li else ''
                for k, v in SKILL.items():
                    t = v[li].replace('{JOBS}', head); assert len(t.split('\n')) <= 3 and max(map(len, t.split('\n'))) <= (55, 24)[li], t
                    entry(k, t, 'MSID_H_FW_Augury' if k.startswith('MSID_H_') else 'MSID_FW_Augury')
            elif fn == 'Achievement':
                for kind, names in SWITCH.items():
                    n = names[li]
                    entry('MATID_Reward_FW_Recruit_%d' % kind, ('Recruit: %s', '招募：%s')[li] % n, 'MATID_Reward_FW_Recruit_67')
                    entry('MATID_H_Reward_FW_Recruit_%d' % kind, ('%s can be recruited.\nSwitch OFF to make this unit not recruitable.',
                          '可招募%s。\n设为OFF后将无法招募。')[li] % n, 'MATID_H_Reward_FW_Recruit_67')
            elif fn == 'System_Hub': entry(GIFTS[0], GIFTS[1 + li], 'Lin_4357')
            else:
                it = iter(text[fn])
                for src in sorted(k for k in m.labels if re.search('_Shi0?(?:_|$)', k) and not k.startswith('MID_EV_') and '_Career_' not in k):
                    label = src.replace('_Shi', '_Nom'); like = src
                    if not fn.startswith(('LG_1', 'LG_2', 'Die')) and src.replace('_Shi', '_Lin') in m.labels: like = src.replace('_Shi', '_Lin')
                    head = m.texts[m.labels[src]].split(b'\0')[0] == b'<TH>'; en, cn, v = ('<TH>', '<TH>', 0) if head else next(it)
                    t = (en, cn)[li]
                    if label.startswith('MID_LGA_'): t = '<BLN>' + t
                    j = entry(label, wrap(t, li, fn), like)
                    speaks = bool(attr(m, j, 3))
                    for n in (14, 15):
                        if attr(m, j, n): put(m, j, n, '')              # story voice lines of the template
                    if speaks: put(m, j, 3, NAME); m.atr_recs[j][53] = v
                    else: assert not v, label
                    if fn.startswith('LG_') or fn == 'Scout':
                        if speaks and not label.startswith('MID_LGA_'): put(m, j, 6, FACE.get(v, ''))
                        if attr(m, j, 7): put(m, j, 7, '拠点_会話開始(アクセス先, ,\u3000EmoTalkMiddleStart)')
                assert next(it, None) is None, fn
            path.write_bytes(enc.compress(m.encode()))
    return made
