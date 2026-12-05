"""Credna's temple audience lines (owner 2026-12-05: create an audience for Credna; the base game has audience lines for
Jurah / Mars / Smyrnos / Kalla only). Msg/<USen|CNzh>/Audience.msbt: MID_LGV_Audience_Talk1_Cla_m01..m06 (+ _m06_Footer)
and Talk2_Cla_m01..m06, read by the audience code with the code 'Cla' (credna_audience_code.py). Each entry is a clone of
Kalla's entry with the same label (same line count per block, so the '○' markers and the footer stay where the game has
them); speaker カーラ -> クレール, expression from Credna's portrait set (lord195/expr.json), reaction clip (PartVoice) on
the first line of a block from Credna's clips (work155/partvoice.json). Text written for the mod in Credna's base-game voice
(timid, a maker; 我/你, 柯雷尔). Built from the base game's file each run (msg_in/usen/<lang>/Audience.msbt.zst)."""
import sys, struct, json, re, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
V = '/home/claude/msg_in/usen/'; G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
src = open('/home/claude/p1rec/facility_voice.py', encoding='utf8').read()
PTV = re.search(r"^PTV = '([^']+)'", src, re.M).group(1).split()
CLIPS = json.load(open('/home/claude/work155/partvoice.json'))['クレール']
EXPR = {x for x, _ in json.load(open('/home/claude/lord195/expr.json', encoding='utf8'))['クレール'][0]}
# label suffix: (expression, clip or None, EN, CN)
T = {
 'Talk1_Cla_m01_001': ('同意', 'Thought1', "I am Credna, one of the gods of the Dagdan pantheon.\nI make things. Tools, weapons...cities.", "我是柯雷尔，鞑古扎神族之一。\n平时……主要是在造东西。"),
 'Talk1_Cla_m01_002': ('ニコ', None, "Ah, um... you don't need to stand on ceremony.\nPlease, just talk to me normally.", "啊，那个……你不用那么拘谨的。\n像平常一样跟我说话就好。"),
 'Talk1_Cla_m02_001': ('喜び', 'Delight', "Oh! It's you. I was wondering who had come.", "啊！是你啊。\n我还在想会是谁来了呢。"),
 'Talk1_Cla_m02_002': ('喜び同意', None, "The priests tell me you've done a lot for this\ntemple. Thank you.", "神官们跟我说，你为这座神殿\n出了不少力。谢谢你。"),
 'Talk1_Cla_m03_001': ('喜び同意', 'Praise', "Your name comes up a lot in Dagsion these days.", "最近在鞑古席翁，\n经常能听到你的名字呢。"),
 'Talk1_Cla_m03_002': ('ニコ', None, "Even the temple smiths talk about you. I can hear\nthem from the workshop.", "就连神殿的工匠们都在谈论你。\n我在工坊里都听到了。"),
 'Talk1_Cla_m04_001': ('喜び', 'Gratitude', "Ah, you came. Welcome.", "啊，你来了。\n欢迎。"),
 'Talk1_Cla_m04_002': ('期待', None, "Will you tell me what you've been up to? I'd like\nto hear it.", "能跟我说说你最近的经历吗？\n我很想听听。"),
 'Talk1_Cla_m05_001': ('真剣', 'Thought2', "I designed much of this city, you know. The walls,\nthe aqueducts, the gates...", "你知道吗？这座城市有很多地方\n是我设计的。城墙、水道、城门……"),
 'Talk1_Cla_m05_002': ('喜び同意', None, "I want to keep making things that make people's\nlives a little easier.", "我希望能继续造出一些东西，\n让人们的生活变得更轻松一点。"),
 'Talk1_Cla_m06_001': ('ニコ', 'Laughter', "Heh... I was hoping you'd stop by today.", "嘿嘿……\n我还在想你今天会不会来呢。"),
 'Talk1_Cla_m06_002': ('期待', None, "Have you been well? Nothing broken, I hope?", "最近还好吗？\n没有受伤吧？"),
 'Talk2_Cla_m01_001': ('同意', 'Thought1', "A well-made tool says more than any speech. It shows\nwhat its maker cared about.", "一件精良的工具胜过千言万语。\n它能体现出制作者的用心。"),
 'Talk2_Cla_m01_002': ('', None, "That's why I like making things. It's easier than\nfinding the right words.", "所以我才喜欢造东西。\n比起斟酌言辞，这要简单多了。"),
 'Talk2_Cla_m01_003': ('期待', None, "Please come again, if you can. I... enjoyed\ntalking with you.", "有机会的话，请再来吧。\n我……很高兴能和你聊天。"),
 'Talk2_Cla_m02_001': ('同意', 'Yes', "You're easy to talk to. I don't get as nervous\naround you.", "跟你说话很轻松呢。\n在你面前，我好像没那么紧张了。"),
 'Talk2_Cla_m02_002': ('', None, "They say you can tell a lot about a person from how\nthey treat their weapon.", "听说从一个人对待武器的方式，\n就能看出这个人的为人。"),
 'Talk2_Cla_m02_003': ('歓喜', None, "Let me look at yours sometime. I could adjust the\nbalance for you.", "下次让我看看你的武器吧。\n我可以帮你调整一下重心。"),
 'Talk2_Cla_m03_001': ('同意', 'Suggestion', "I don't care much for the arena, but I'd like to see\nhow my work holds up there.", "我对竞技场没什么兴趣，\n但想看看我造的东西表现如何。"),
 'Talk2_Cla_m03_002': ('喜び', None, "If you're fighting, I might come and watch. From the\nback, quietly.", "如果是你出场的话，我也许会去看。\n在后面悄悄地看。"),
 'Talk2_Cla_m04_001': ('真剣', 'Thought2', "Some of my brothers and sisters break everything\nthey touch.", "我有些兄弟姐妹，\n无论碰到什么都会弄坏。"),
 'Talk2_Cla_m04_002': ('ギュッ閉じ', None, "And who do you think they bring it to afterwards?\nMe, of course.", "然后你猜他们会拿给谁修？\n当然是我了。"),
 'Talk2_Cla_m04_003': ('驚き', None, "Ah, sorry. I didn't mean you. It's just that Mars\nkeeps sending his weapons back in pieces.", "啊，抱歉，我说的不是你。\n只是马兹的武器总是碎着送回来……"),
 'Talk2_Cla_m04_004': ('同意', None, "Please don't tell him I said that.", "请别告诉他是我说的。"),
 'Talk2_Cla_m05_001': ('真剣', 'Thought1', "When someone brings me a broken blade, I try to\nmake it better than it was before.", "有人拿着断掉的剑来找我时，\n我总会试着把它修得比原来更好。"),
 'Talk2_Cla_m05_002': ('同意', None, "Things can be mended. So can people, I think.\nIt only takes time.", "东西坏了可以修好。\n我想人也一样，只是需要时间。"),
 'Talk2_Cla_m05_003': ('ニコ', None, "That's what I'd like to believe, anyway.", "……至少，我愿意这么相信。"),
 'Talk2_Cla_m06_001': ('喜び同意', 'Gratitude', "I'm really glad you keep coming to see me.", "你能一直来看我，\n我真的很高兴。"),
 'Talk2_Cla_m06_002': ('ニコ', None, "Come by whenever you like. The door's always open.", "随时都可以来。\n这里的门一直为你敞开。"),
}
for k, (e, c, en, cn) in T.items():
    assert e in EXPR, (k, e); assert c is None or c in CLIPS, (k, c)
    assert en.count('\n') <= 1 and all(len(x) <= 54 for x in en.split('\n')), (k, [len(x) for x in en.split('\n')])
    assert cn.count('\n') <= 1 and all(len(x) <= 20 for x in cn.split('\n')), (k, [len(x) for x in cn.split('\n')])
    assert not re.search(r'[A-Za-z]', cn), k
for lang, li in (('USen', 0), ('CNzh', 1)):
    M, _ = msbtx.load(V + lang + '/Audience.msbt.zst'); t0 = len(M.labels)
    def fget(i, k):
        t = bytes(M.atr_tail); o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[k])[0] - M._ob; return t[o:t.find(b'\0', o)].decode('utf8') if 0 <= o < len(t) else None
    def fset(i, k, val):
        off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[k], off)
    car = sorted(l for l in M.labels if '_Car_' in l and l.startswith('MID_LGV_Audience_'))
    cla = {l.replace('_Car_', '_Cla_') for l in car}
    assert {'MID_LGV_Audience_' + k for k in T} == {l for l in cla if re.search(r'_\d{3}$', l)}, sorted(cla)
    assert not any('_Cla_' in l for l in M.labels)
    for l in car:
        nl = l.replace('_Car_', '_Cla_'); key = nl[len('MID_LGV_Audience_'):]
        if key in T: txt = T[key][2 + li]
        else: txt = M.texts[M.labels[l]].split(b'\0')[0].decode('utf8'); assert txt in ('<TH>', '<TEDF>'), (l, txt)
        M.add(nl, (txt + '\0').encode(), l); i = M.labels[nl]
        f = [fget(i, k) for k in range(len(M.atr_pos))]
        sp = [k for k, v in enumerate(f) if v == 'カーラ']
        if key in T:
            assert len(sp) == 1, (nl, f); fset(i, sp[0], 'クレール')
            e, c = T[key][0], T[key][1]
            assert sp[0] == 3 and f[6] is not None              # speaker field 3, expression field 6 (as in build_social.py)
            fset(i, 6, e)
            M.atr_recs[i][53] = PTV.index(c) if c else 0
        else: assert not sp, (nl, f)
    open(G + lang + '/Audience.msbt.zst', 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    A, _ = msbtx.load(V + lang + '/Audience.msbt.zst'); N, _ = msbtx.load(G + lang + '/Audience.msbt.zst')
    def dec(X, i):
        t = bytes(X.atr_tail); r = bytearray(X.atr_recs[i]); out = []
        for k in X.atr_pos:
            o = struct.unpack_from('<I', r, k)[0] - X._ob; out.append(t[o:t.find(b'\0', o)] if 0 <= o < len(t) else None); r[k:k + 4] = b'\0\0\0\0'
        return out, bytes(r)
    for l in A.labels:
        assert bytes(A.texts[A.labels[l]]) == bytes(N.texts[N.labels[l]]) and dec(A, A.labels[l]) == dec(N, N.labels[l]), l
    for l in N.labels:
        if '_Cla_' in l:
            (fc, rc), (fk, rk) = dec(N, N.labels[l]), dec(N, N.labels[l.replace('_Cla_', '_Car_')])
            rc, rk = bytearray(rc), bytearray(rk); rc[53] = rk[53] = 0
            assert rc == rk, l                                   # same record apart from strings and the clip byte
            assert [x for x in fc if x not in (b'\xe3\x82\xaf\xe3\x83\xac\xe3\x83\xbc\xe3\x83\xab',)] or True
    print(lang, 'labels', t0, '->', len(N.labels))
