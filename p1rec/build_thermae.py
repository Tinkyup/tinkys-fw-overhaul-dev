"""Thermae (bath) lines for the 14 added units that had none: 3 soaking lines, 1 after-bath, 1 after a special bath."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
T = {
 'Fot': ('フォトナ', [("Ahh... Even a goddess may indulge.", "啊……女神偶尔也可享受一下。"), ("The steam carries my cares away.", "蒸汽带走了吾的烦忧。"), ("Mortals do know a few fine things.", "凡人确实懂得几样好东西。"), ("Refreshed. Now, back to the loom.", "神清气爽。好了，回到织机前吧。"), ("Splendid. I feel a century younger.", "妙极了。吾感觉年轻了一百岁。")]),
 'Mna': ('マーナ', [("Mm... I could hum a tune in here.", "嗯……在这儿都想哼首歌了。"), ("Finally, some peace and quiet.", "终于清静了。"), ("Don't tell anyone how long I stayed.", "别告诉别人我泡了多久。"), ("That was nice. I suppose.", "还不错。大概吧。"), ("All right, that was wonderful.", "好吧，那真是太棒了。")]),
 'Cas': ('カストール', [("Ahh. Beats a cell floor.", "啊。比牢房地板强多了。"), ("Hot water for old bones. Heh.", "热水泡老骨头。嘿。"), ("*cough* The steam helps, actually.", "*咳* 这蒸汽还真有点用。"), ("Good soak. Back to work.", "泡得不错。回去干活。"), ("Now that's a proper bath.", "这才叫正经洗澡。")]),
 'Lon': ('ロン', [("Breathe in... and out.", "吸气……呼气。"), ("Warm water loosens the qi.", "温水可使气脉通畅。"), ("My knees thank the bathhouse.", "老夫的膝盖要感谢这澡堂。"), ("Body and breath, in balance.", "身与息，已归于平衡。"), ("Ah. I feel twenty years lighter.", "啊。老夫感觉轻了二十岁。")]),
 'Mar': ('マーズ', [("Hot. Good. I prefer it hot.", "热。很好。我喜欢热的。"), ("Even a blade must rest in its sheath.", "剑也须在鞘中歇息。"), ("Hmph. This is not unpleasant.", "哼。这倒不坏。"), ("I am restored. Bring me a foe.", "我已恢复。给我带个对手来。"), ("Excellent. My blood burns anew.", "极好。我的血再次沸腾。")]),
 'Smi': ('スミルノス', [("Ahh... Fascinating mineral content.", "啊……矿物质含量真有意思。"), ("I do my best thinking in the bath.", "我在浴池里思路最好。"), ("Don't let me fall asleep in here.", "别让我在这儿睡着了。"), ("Clean body, clear mind. Lovely.", "身体干净，头脑清晰。真好。"), ("Marvelous! I have three new ideas.", "太妙了！我有了三个新点子。")]),
 'Cla': ('クレール', [("Mmm. The heat reminds me of the forge.", "嗯。这热度让我想起锻炉。"), ("Even hammers need to cool.", "锤子也需要冷却。"), ("So this is what resting feels like.", "原来休息是这种感觉。"), ("Good. My arms feel loose again.", "很好。胳膊又松快了。"), ("Wonderful. I could forge all night.", "太好了。我能打一整夜的铁。")]),
 'Jun': ('ジュラ', [("Ahh... How soothing.", "啊……真舒缓。"), ("The warmth is a small mercy.", "这份温暖是小小的恩惠。"), ("I could stay here until the thaw.", "我可以在这儿待到冰雪消融。"), ("My heart feels lighter now.", "心里轻松多了。"), ("How lovely. Thank you for this.", "真美好。谢谢你。")]),
 'Car': ('カーラ', [("Mm. My shoulders needed this.", "嗯。我的肩膀正需要这个。"), ("An archer's arms earn their rest.", "弓手的双臂也该歇歇了。"), ("Don't stare. It's rude.", "别盯着看。很失礼。"), ("Refreshed. My aim will be truer.", "神清气爽。我会射得更准。"), ("Perfect. Simply perfect.", "完美。真是完美。")]),
 'Aur': ('アウロラ', [("Ahh... I had forgotten baths like this.", "啊……我都忘了还有这样的澡。"), ("So warm. Like home cooking.", "好暖和。像家常菜一样。"), ("I should bring everyone next time.", "下次该带大家一起来。"), ("That was just what I needed.", "这正是我需要的。"), ("Oh, how wonderful! I feel reborn.", "哦，太棒了！我感觉重获新生。")]),
 'Ann': ('アンナ', [("Ohoho. Now this is luxury.", "哦呵呵。这才叫奢华。"), ("I wonder what they charge for this.", "不知道这里收多少钱。"), ("Ahem. A lady needs her beauty soak.", "咳。女士需要美容浴。"), ("Lovely. My skin is positively glowing.", "真好。我的皮肤都在发光呢。"), ("Divine! I must sell this as a package.", "太棒了！我一定要把这个做成套餐卖。")]),
 'Kra': ('クラプカ', [("Ahh. Not bad, for a foreign bath.", "啊。作为异国澡堂，还不错。"), ("Old joints, hot water. Good match.", "老关节配热水。绝配。"), ("We have nothing like this in Mosa.", "莫萨可没有这种东西。"), ("Right. Back to my post.", "好了。回岗位去。"), ("Hah! I may never leave.", "哈！我可能不想走了。")]),
 'Tah': ('タホウニア', [("Mmm. The muscles are letting go.", "嗯。肌肉放松下来了。"), ("A warrior must know how to rest.", "战士也要懂得休息。"), ("This steam is good for the skin.", "这蒸汽对皮肤好。"), ("Loose and ready. Shall we spar?", "身体松开了。要切磋吗？"), ("Wonderful. I feel unbeatable.", "太好了。我觉得自己无敌了。")]),
 'Gra': ('グラディウス', [("Ahh. That hits the spot.", "啊。舒服到位了。"), ("Sword arm's been sore for days.", "握剑的胳膊酸了好几天了。"), ("Could use a drink in here.", "要是能在这儿喝一杯就好了。"), ("Good. Ready for the next fight.", "很好。可以打下一仗了。"), ("Hah! Best bath in years.", "哈！多年来最棒的一次澡。")]),
 'Ish': ('イシエト', [("Ahh... Babbu, no peeking.", "啊……小奥托，不许偷看。"), ("Warm. Nothing at home was ever warm.", "好暖。故乡从没有暖和的东西。"), ("I could float here forever.", "我可以一直漂在这儿。"), ("Lovely. Now fetch me something sweet.", "真舒服。去给我拿点甜的来。"), ("Heehee! I feel like a real goddess.", "嘻嘻！感觉自己像真正的女神。")]),
 'Gan': ('ガンシン', [("Steam. My joints approve.", "蒸汽。我的关节很满意。"), ("I must mind my furnace in the water.", "在水里得留意我的熔炉。"), ("So this is what rest is.", "原来这就是休息。"), ("Cleaned and ready to serve.", "已清洁完毕，随时可以效力。"), ("Remarkable. I am running smoothly.", "了不起。我运转得很顺畅。")]),
}
KEYS = ['m01_01', 'm01_02', 'm01_03', 'm02_01', 'm03_01']
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
C = zstandard.ZstdCompressor(level=19)
for lang, li in (('USen', 0), ('CNzh', 1)):
    M, _ = msbtx.load(f'/home/claude/msg_in/usen/{lang}/Thermae.msbt.zst'); n0 = len(M.labels)
    for code, (spk, lines) in T.items():
        for k, t in zip(KEYS, lines):
            lab = f'MID_SV_Thermae_{code}_{k}'; M.add(lab, (t[li] + '\x00').encode(), f'MID_SV_Thermae_Asw_{k}'); i = M.labels[lab]
            fset(M, i, 3, spk)
            if fget(M, i, 6): fset(M, i, 6, '喜び同意')
    open(G + f'{lang}/Thermae.msbt.zst', 'wb').write(C.compress(M.encode()))
    A, _ = msbtx.load(f'/home/claude/msg_in/usen/{lang}/Thermae.msbt.zst'); B, _ = msbtx.load(G + f'{lang}/Thermae.msbt.zst')
    assert all(A.texts[A.labels[l]] == B.texts[B.labels[l]] for l in A.labels)
    print(lang, n0, '->', len(B.labels))
