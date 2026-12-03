src = open('/home/claude/p1rec/build_pair_msgs.py', encoding='utf8').read()
exec(src[:src.index('SK_T = {')])
LOG = {
 1: ("\"EX-091. I have left Solomon. My body stays\nbehind. Only this record travels. I begin\nmy search for Anatolia here.\"",
     "“EX-091。我离开了索罗门之地。\n身体留在那里，上路的只有这段记录。\n我从这里开始寻找爱娜特莉亚。”"),
 2: ("\"EX-089. The laboratories are silent. Those\nwho made me are long gone. No trace of her\nhere. I move on to the next Megalith.\"",
     "“EX-089。实验设施一片寂静。\n制造我的人早已不在。这里没有她的\n踪迹。我前往下一座石标。”"),
 3: ("\"EX-207. The old network still carries me\nfrom stone to stone. She walks the world\nabove. I am certain of it now.\"",
     "“EX-207。古老的交通网络仍能把我\n从一座石标送往另一座。她就走在\n地上的世界。如今我确信无疑。”"),
 4: ("\"EX-118. I watched the surface from here.\nA girl who carries Nuwa's light. Anatolia,\ndaughter of Nuwa. She lives.\"",
     "“EX-118。我从这里观测了地表。\n一个带着女娲之光的少女。\n爱娜特莉亚，女娲之女。她还活着。”"),
 5: ("\"EX-053. I cannot reach her like this. A\nrecord cannot knock on a door. I will go\nwhere people gather, and ask.\"",
     "“EX-053。这副模样无法到她身边。\n记录是敲不了门的。\n我要去人群聚集之处打听。”"),
 6: ("\"EX-061. Final record. I am going to\nDagsion. If you hear this, bring it to me.\nI will know you walked my road.\"",
     "“EX-061。最后的记录。我要前往\n帝都鞑古席翁。若你听到，请把它带给我。\n我便知道你走过了我走的路。”")}
IT = {}
for n, (e, c) in LOG.items():
    IT['MIID_FW_VoiceLog%03d' % n] = ("Voice Log No. %03d" % n, "语音记录 No.%03d" % n); IT['MIID_H_FW_VoiceLog%03d' % n] = (e, c)
SC = {'m01_001': ("My name is Orpheus. I am searching for\nAnatolia, daughter of Nuwa.", "我的名字是奥尔菲乌斯。\n我在寻找爱娜特莉亚，女娲之女。"),
      'm01_002': ("What you see is only a record. My body\nwaits for her in Solomon.", "你所见的只是一段记录。\n我的身体在索罗门之地等她。"),
      'm01_003': ("A record cannot tell one face from another.\nUntil I am sure, may I walk beside you?", "记录分辨不出人的面孔。\n在确认之前，我可以与你同行吗？"),
      'm02_001': ("Thank you. Then I will search for her\nfrom your side.", "谢谢。那我就在你身边\n继续寻找她。"),
      'm02_002': ("I have waited a long time. I can walk\na little longer.", "我已经等了很久。\n再走一段路也无妨。"),
      'm03_001': ("I see. Then I will keep searching here.\nI am very good at waiting.", "我明白了。那我继续在这里找。\n等待是我最擅长的事。"),
      'm04_001': ("Not yet, I think. The world has not\nspoken your name to me.", "我想还不是时候。\n世界尚未向我提起你的名字。"),
      'm04_002': ("If you meet Anatolia, tell her that\nOrpheus is still waiting.", "若你遇见爱娜特莉亚，请转告她，\n奥尔菲乌斯还在等。"),
      'm05_001': ("You came back. I am still searching\nfor Anatolia.", "你回来了。\n我仍在寻找爱娜特莉亚。"),
      'm05_002': ("I left records of my search by the Grand\nMegaliths. The last one lies in Magellan.", "我在各座伟大石标旁留下了\n寻找的记录。最后一段在麦哲伦。"),
      'm05_003': ("Bring me Voice Log No. 006. Then I will\nknow you can follow where I have been.", "请把语音记录 No.006带给我。\n这样我便知道你能追上我的足迹。"),
      'm06_001': ("My own voice. Then you truly walked the\nroad I walked.", "是我自己的声音。\n那么你确实走过了我走的路。"),
      'm06_002': ("I will go with you. If she is near,\nI will know in time.", "我随你同行。\n若她就在近旁，我迟早会知道。"),
      'm07_001': None,
      'm08_001': ("You do not have the record yet. That is\nall right.", "你还没有拿到那段记录。\n没关系。"),
      'm08_002': ("It lies by the Grand Megalith of Magellan.\nI will wait.", "它就在伟大石标麦哲伦旁。\n我会等。")}
for lang, li in (('USen', 0), ('CNzh', 1)):
    d = G + f'Msg/{lang}/'
    def run(fn, items, spk=None):
        M, _ = msbtx.load(d + fn); n0 = len(M.labels)
        for lab, txt, like in items: put(M, lab, txt, like, spk)
        open(d + fn, 'wb').write(C.compress(M.encode())); print(lang, fn, len(M.labels) - n0)
    items = [(l, t[li], 'MIID_H_FW_SolelPermission' if '_H_' in l else 'MIID_FW_SolelPermission') for l, t in IT.items()]
    for lab, txt, _ in items:
        for ln in txt.split('\n'): assert len(ln) <= (46 if li == 0 else 20), (lab, ln, len(ln))
    run('Item.msbt.zst', items)
    it = []
    for m in ('m01', 'm02', 'm03', 'm04', 'm05', 'm06', 'm07', 'm08'):
        it.append((f'MID_LGV_Scout_Orp_{m}', '<TH>', f'MID_LGV_Scout_Cas_{m}'))
        for k, t in SC.items():
            if k.startswith(m): it.append((f'MID_LGV_Scout_Orp_{k}', (t or SC['m03_001'])[li], f'MID_LGV_Scout_Cas_{k}'))
    for lab, txt, _ in it:
        for ln in txt.split('\n'): assert len(ln) <= (52 if li == 0 else 24), (lab, ln)
    run('Scout.msbt.zst', it, 'オルフェウス')
    M, _ = msbtx.load(d + 'Scout.msbt.zst')
    for l in sorted(x for x in M.labels if '_Orp_' in x):
        i = M.labels[l]; print('  ', l[18:], repr(M.texts[i].split(b'\0')[0].decode())[:70], fget(M, i, 3))
    assert sorted(x.replace('Orp', 'Cas') for x in M.labels if '_Orp_m0' in x) == sorted(x for x in M.labels if '_Cas_m0' in x)
