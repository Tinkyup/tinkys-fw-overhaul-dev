"""Eishet / Yanjin: the remaining per-unit line families a regular recruit has - arena training, temple service,
world-map exploring / camp / failed capture, task-strength lines, fast-travel help. Cloned from Troy's entries
(speaker swapped, short voice clip by mood)."""
import sys, struct, re, os, zstandard
sys.path.insert(0, '/home/claude'); import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; V = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
VOX = {'Ish': dict(n=['MID_EV11_068_m01_007', 'MID_EV11_068_m01_003'], h=['MID_MV11_07_m004', 'MID_EV14_055_m01_011'], s=['MID_EV14_055_m01_029']),
       'Gan': dict(n=['MID_EV12_013_m01_014', 'MID_EV12_105_m01_001'], h=['MID_EV12_013_m01_014'], s=['MID_EV14_068_m01_017'])}
SPK = {'Ish': 'イシエト', 'Gan': 'ガンシン'}
# file -> [(label pattern with %s, mood, {code: (EN, CN)})]
T = {
 'Arena_Train': [
  ('MID_SV_ArenaTrain_%s_m01_01', 'n', {'Ish': ("Oh? You might actually be worth my time.", "哦？你也许真的值得我花时间。"), 'Gan': ("I must not underestimate you.", "我不该小看您。")}),
  ('MID_SV_ArenaTrain_%s_m02_01', 'n', {'Ish': ("Show me something worth watching.", "让我看点值得一看的。"), 'Gan': ("Let us measure your ability.", "让我们测一测您的实力。")}),
  ('MID_SV_ArenaTrain_%s_m03_01', 'h', {'Ish': ("Come on, come on! Don't bore me.", "来嘛，来嘛！别让我无聊。"), 'Gan': ("Please, do not hold back.", "请不要手下留情。")}),
  ('MID_SV_ArenaTrain_%s_m04_01', 'h', {'Ish': ("Heehee. Was that all you had?", "嘻嘻。你就这点本事？"), 'Gan': ("My fire has not gone out yet.", "我的火焰还没熄灭。")}),
  ('MID_SV_ArenaTrain_%s_m05_01', 'h', {'Ish': ("That was fun. Again sometime?", "真好玩。下次再来？"), 'Gan': ("A useful exercise. Thank you.", "很有益的练习。谢谢您。")}),
  ('MID_SV_ArenaTrain_%s_m06_01', 's', {'Ish': ("Hmph. I wasn't even trying.", "哼。我根本没认真。"), 'Gan': ("I failed. I will train further.", "我失败了。我会继续训练。")})],
 'Serve': [
  ('MID_SV_Serve_%s_m01_01', 'n', {'Ish': ("Fine. Let's get this over with.", "好吧。赶紧做完算了。"), 'Gan': ("I am ready to begin.", "我准备好了。")}),
  ('MID_SV_Serve_%s_m01_02', 'h', {'Ish': ("Serving a god. Me! How funny.", "侍奉神明。我来！真好笑。"), 'Gan': ("Precision is a form of devotion.", "精确也是一种奉献。")}),
  ('MID_SV_Serve_%s_m01_03', 'n', {'Ish': ("Temples make Babbu nervous.", "神殿让小奥托很紧张。"), 'Gan': ("I would rather serve my lady.", "我更愿意侍奉大人。")}),
  ('MID_SV_Serve_%s_m01_04', 'h', {'Ish': ("I'm rather good at this.", "我还挺擅长这个的。"), 'Gan': ("This task suits me.", "这项工作很适合我。")}),
  ('MID_SV_Serve_%s_m01_05', 's', {'Ish': ("Are we done yet? I'm tired.", "还没完吗？我累了。"), 'Gan': ("My joints are beginning to heat.", "我的关节开始发热了。")}),
  ('MID_SV_Serve_%s_m01_06', 'n', {'Ish': ("Careful. I hate sloppy work.", "小心点。我讨厌马虎。"), 'Gan': ("Haste produces errors.", "匆忙会出错。")}),
  ('MID_SV_Serve_%s_m02_01', 'h', {'Ish': ("Perfect! Praise me. Go on.", "完美！夸夸我。快点。"), 'Gan': ("Completed without a single error.", "完成了，没有一处差错。")}),
  ('MID_SV_Serve_%s_m03_01', 'n', {'Ish': ("That's enough for today.", "今天就到这儿吧。"), 'Gan': ("My work here is finished.", "我在这里的工作结束了。")}),
  ('MID_SV_Serve_%s_m04_01', 'h', {'Ish': ("Not bad at all, was it?", "还不赖吧？"), 'Gan': ("An acceptable result.", "结果尚可。")}),
  ('MID_SV_Serve_%s_m05_01', 's', {'Ish': ("Ugh. Babbu distracted me.", "呃。是小奥托害我分心了。"), 'Gan': ("Apologies. I performed poorly.", "抱歉。我表现不佳。")})],
 'Gmap_Explore': [
  ('MID_Gmap_Explore_BAD_%s_001', 's', {'Ish': ("Nothing. How dull.", "什么都没有。真无聊。"), 'Gan': ("I found nothing. Apologies.", "我一无所获。抱歉。")}),
  ('MID_Gmap_Explore_GOOD_%s_001', 'n', {'Ish': ("Look what I found.", "看我找到了什么。"), 'Gan': ("The search was productive.", "搜索颇有成果。")}),
  ('MID_Gmap_Explore_PERFECT_%s_001', 'h', {'Ish': ("Treasure! Babbu, we're rich!", "宝物！小奥托，我们发财了！"), 'Gan': ("An exceptional find.", "非同一般的发现。")})],
 'Gmap_Wait': [
  ('MID_Gmap_Fix_Normal_%s_m01_001', 'n', {'Ish': ("Camping. How quaint. Where is my bed?", "露营。真新鲜。我的床呢？"), 'Gan': ("I do not sleep. I will keep the watch.", "我不睡觉。我来守夜。")}),
  ('MID_Gmap_Fix_Normal_%s_m02_001', 'h', {'Ish': ("Babbu likes the campfire. So do I.", "小奥托喜欢篝火。我也是。"), 'Gan': ("The fire is small. Mine burns hotter.", "这火很小。我的烧得更旺。")}),
  ('MID_Gmap_Fix_Normal_%s_m03_001', 'n', {'Ish': ("Tell me a story. A bloody one.", "给我讲个故事。要血腥的。"), 'Gan': ("I am recording today's march.", "我在记录今天的行军。")}),
  ('MID_Gmap_Fix_Normal_%s_m04_001', 'n', {'Ish': ("The stars look the same from here.", "从这儿看，星星还是一样的。"), 'Gan': ("My lady is resting. Speak softly.", "大人在休息。请小声些。")}),
  ('MID_Gmap_Fix_Normal_%s_m05_001', 'n', {'Ish': ("Hm? Don't mind me.", "嗯？别管我。"), 'Gan': ("Hm? I require nothing.", "嗯？我什么都不需要。")})],
 'Gmap_CaptureAnimal': [
  ('MID_Gmap_CaptureAnimalFailed_%s_001', 's', {'Ish': ("It ran away. Rude.", "它跑掉了。真没礼貌。"), 'Gan': ("It escaped. I was too slow.", "它逃走了。是我太慢。")})],
 'LikesDislikes': [
  ('MID_Strengths_%s_m01', 's', {'Ish': ("Must I? Really?", "非做不可吗？真的？"), 'Gan': ("This exceeds my design.", "这超出了我的设计。")}),
  ('MID_Strengths_%s_m02', 'n', {'Ish': ("I suppose I can manage.", "大概能应付吧。"), 'Gan': ("It can be done.", "可以做到。")}),
  ('MID_Strengths_%s_m03', 'h', {'Ish': ("Easy. Watch me.", "简单。看我的。"), 'Gan': ("Leave it to me.", "交给我吧。")}),
  ('MID_Strengths_%s_m04', 'h', {'Ish': ("This is what I was made for!", "我就是为此而生的！"), 'Gan': ("This is my purpose.", "这正是我的使命。")})],
}
FT = {'MID_FT_CharacterHelp_Ile': ("A daughter of the underworld posing as a goddess.", "假扮女神的冥界之女。"), 'MID_FT_CharacterHelp_Gan': ("Lady Iliana's devoted servant.", "伊莉亚娜大人忠诚的侍从。")}
n = 0
for lang, li in (('USen', 0), ('CNzh', 1)):
    for fn, rows in list(T.items()) + [('System_Facility', None)]:
        p = G + f'{lang}/{fn}.msbt.zst'; src = p if os.path.exists(p) else V + f'{lang}/{fn}.msbt.zst'
        M, _ = msbtx.load(src)
        def fget(i, k):
            o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[k])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
        def fset(i, k, val):
            off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[k], off)
        if rows is None:
            for lab, t in FT.items():
                b = (t[li] + '\x00').encode()
                if lab in M.labels: M.texts[M.labels[lab]] = b
                else: M.add(lab, b, 'MID_FT_CharacterHelp_Tro')
                n += 1
        else:
            cnt = {}
            for pat, md, d in rows:
                like = pat % 'Tro'; assert like in M.labels, like
                for code, t in d.items():
                    lab = pat % code; b = (t[li] + '\x00').encode()
                    if lab in M.labels: M.texts[M.labels[lab]] = b
                    else: M.add(lab, b, like)
                    i = M.labels[lab]
                    if M.atr:
                        for k in range(len(M.atr_pos)):
                            if fget(i, k) == 'トロイア': fset(i, k, SPK[code])
                        if len(M.atr_pos) >= 16:
                            o = VOX[code][md]; q = cnt.get((code, md), 0); cnt[(code, md)] = q + 1; fset(i, 14, o[q % len(o)]); fset(i, 15, o[q % len(o)])
                    n += 1
        open(p, 'wb').write(C.compress(M.encode()))
print('entries written', n // 2, 'per language')
