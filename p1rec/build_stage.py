"""Theatre lines for the 14 added units that had none: Stage_Act (after performing: great / good / fair / poor) and
Stage_Watch (after watching: great / good / poor)."""
import sys, struct, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'
# code: (speaker, [act great, act good, act fair, act poor], [watch great, watch good, watch poor])
T = {
 'Fot': ('フォトナ', [("Hah! The crowd adores me, as is proper.", "哈！观众爱戴吾，理所当然。"), ("A fine showing. Fate smiled on us.", "演得不错。命运眷顾了我们。"), ("Passable. The threads held together.", "尚可。丝线总算没散。"), ("Let us never speak of this again.", "此事休要再提。")],
         [("Marvelous! Mortals do know how to tell a tale.", "精彩！凡人确实会讲故事。"), ("A pleasant diversion.", "颇为愉快的消遣。"), ("I have watched centuries pass more quickly.", "吾看过的几百年都比这过得快。")]),
 'Mna': ('マーナ', [("Did you hear that applause? Not bad at all.", "听到那掌声了吗？相当不错。"), ("We hit every note that mattered.", "重要的音我们都唱准了。"), ("It was fine. I've done better.", "还行。我演过更好的。"), ("Ugh. Forget you ever saw that.", "呃。忘了你看过这场吧。")],
         [("Now that was a performance.", "这才叫表演。"), ("Good rhythm. I liked the music.", "节奏不错。我喜欢那音乐。"), ("They were flat the whole time.", "他们从头到尾都跑调。")]),
 'Cas': ('カストール', [("Heh. Who knew I had it in me?", "嘿。谁知道我还有这本事？"), ("Went well. The crowd was kind.", "挺顺利的。观众很给面子。"), ("I remembered my lines. That's a win.", "台词我都记住了。这就算赢。"), ("I'd rather face a cavalry charge.", "我宁可去面对骑兵冲锋。")],
         [("Hah! Best night I've had in years.", "哈！这是我多年来最棒的一晚。"), ("Good show. Worth the seat.", "好戏。值这个座位。"), ("*cough* I nodded off halfway.", "*咳* 我看到一半睡着了。")]),
 'Lon': ('ロン', [("The stage, too, is a place of training.", "舞台也是修行之地。"), ("We moved as one. Well done, all.", "我们如一人般行动。大家辛苦了。"), ("Adequate. There is room to grow.", "尚可。还有进步的余地。"), ("I misstepped. I shall reflect on it.", "老夫失误了。当好好反省。")],
         [("Beautiful. The spirit was in every motion.", "真美。每个动作都有神韵。"), ("A worthy effort. I enjoyed it.", "值得称赞。老夫看得很开心。"), ("They did not listen to one another.", "他们没有倾听彼此。")]),
 'Mar': ('マーズ', [("Victory! Even here, I do not lose.", "胜利！即便在此，我也不会输。"), ("A solid performance. I am satisfied.", "扎实的表演。我很满意。"), ("Acceptable. The stage is a strange battlefield.", "尚可。舞台真是个奇怪的战场。"), ("A defeat. I will train harder.", "败了。我会加倍苦练。")],
         [("Magnificent! My blood is stirred.", "壮观！我热血沸腾。"), ("They fought well up there.", "他们在台上打得不错。"), ("Weak. No fire in it at all.", "太弱了。毫无火气。")]),
 'Smi': ('スミルノス', [("Splendid! I must write this down.", "太棒了！我得记下来。"), ("The timing was nearly perfect.", "时机几乎完美。"), ("An interesting experiment, at least.", "至少是个有趣的实验。"), ("My hypothesis about acting was wrong.", "我对演戏的假设是错的。")],
         [("Fascinating! What clever staging.", "有意思！多么巧妙的舞台设计。"), ("Quite enjoyable. Good structure.", "相当愉快。结构不错。"), ("I solved three equations instead.", "我转而解了三道方程。")]),
 'Cla': ('クレール', [("They cheered! I didn't break anything!", "他们欢呼了！我什么都没弄坏！"), ("Good work. Like a clean strike.", "干得好。像一记干净的锤击。"), ("It held together. Barely.", "总算没散架。勉强。"), ("I hammered that one flat. Sorry.", "这场被我砸扁了。抱歉。")],
         [("Wonderful! Such fine craftsmanship.", "太棒了！多么精良的手艺。"), ("Well made. I liked the props.", "做得好。我喜欢那些道具。"), ("Needed more time in the forge.", "还得在炉子里多炼炼。")]),
 'Jun': ('ジュラ', [("Oh my... They liked it so much.", "哎呀……他们这么喜欢。"), ("I am glad it brought them joy.", "能给他们带来欢乐，我很高兴。"), ("It went quietly. That is enough.", "平平静静地演完了。这就够了。"), ("I am so sorry, everyone.", "对不起，各位。")],
         [("How lovely. I was moved to tears.", "多美啊。我感动得落泪了。"), ("A gentle, pleasant play.", "一出温和宜人的戏。"), ("The poor dears tried their best.", "那些可怜的孩子尽力了。")]),
 'Car': ('カーラ', [("A perfect shot, straight to their hearts.", "完美一箭，直中人心。"), ("On target. Well done.", "正中靶心。干得好。"), ("Near the mark. It will do.", "差一点。还行。"), ("A clean miss. How embarrassing.", "完全脱靶。真丢人。")],
         [("Exquisite. Every line found its mark.", "精妙。每句台词都正中靶心。"), ("Graceful. I approve.", "优雅。我认可。"), ("They missed, again and again.", "他们一次又一次地脱靶。")]),
 'Aur': ('アウロラ', [("Everyone was smiling! I'm so happy!", "大家都在笑！我好开心！"), ("That went nicely, didn't it?", "演得挺好的，对吧？"), ("We did all right. Shall we eat?", "我们还不错。去吃饭吧？"), ("Oh dear. I forgot my lines.", "哎呀。我忘词了。")],
         [("That was wonderful! I want to see it again.", "太精彩了！我还想再看一遍。"), ("What a nice evening.", "多美好的夜晚。"), ("Oh... Well, they worked hard.", "哦……嗯，他们很努力了。")]),
 'Ann': ('アンナ', [("Ohohoho! A sold-out sensation!", "哦呵呵呵！场场爆满的轰动！"), ("A tidy profit in applause.", "掌声的利润颇丰。"), ("We broke even, artistically.", "艺术上算是收支平衡。"), ("Ahem. No refunds.", "咳。概不退款。")],
         [("Worth every coin! And I counted them.", "每一枚钱都值！我可是数过的。"), ("Good value for the ticket.", "这票价很值。"), ("I want my money back.", "我要退钱。")]),
 'Kra': ('クラプカ', [("Hah! Mosa would be proud.", "哈！莫萨会为我骄傲的。"), ("A disciplined performance.", "一场纪律严明的演出。"), ("We held formation. Good enough.", "阵型没乱。够了。"), ("A rout. Don't tell my king.", "一场溃败。别告诉我的国王。")],
         [("Well fought! Er, well acted.", "打得好！呃，演得好。"), ("A fine evening's entertainment.", "一晚不错的消遣。"), ("I've seen better drills.", "我见过更像样的操练。")]),
 'Tah': ('タホウニア', [("They loved it! What a rush.", "他们爱死了！真痛快。"), ("Smooth as a good kata.", "像一套漂亮的套路一样流畅。"), ("Not bad for a warrior, hm?", "对一个战士来说不赖吧？"), ("I'd rather wrestle a python.", "我宁可去跟蟒蛇摔跤。")],
         [("Amazing! I was on the edge of my seat.", "太棒了！我一直坐立不安。"), ("Good fun. I'd watch it again.", "很有趣。我愿意再看一次。"), ("My legs fell asleep.", "我腿都坐麻了。")]),
 'Gra': ('グラディウス', [("Hah! First ovation of my life.", "哈！这辈子头一回被喝彩。"), ("Went well. Drinks are on me.", "挺顺利的。酒我请。"), ("Got through it in one piece.", "总算全须全尾地演完了。"), ("Never again. Hand me my sword.", "再也不演了。把剑给我。")],
         [("Now that was worth the ale I missed.", "为这场戏少喝的酒，值了。"), ("Good show. Solid swordplay.", "好戏。剑戏扎实。"), ("Should've stayed at the tavern.", "早知道就待在酒馆了。")]),
 'Ish': ('イシエト', [("Did you hear them cheer? For me!", "听到欢呼了吗？是为我！"), ("That went well. Babbu clapped.", "演得不错。小奥托鼓掌了。"), ("It was fine. I've had better days.", "还行。我有过更好的日子。"), ("Hmph. The stage was at fault.", "哼。是舞台的错。")],
         [("Wonderful! So much heartbreak!", "太棒了！好多心碎的场面！"), ("Not bad. I stayed awake.", "不坏。我没睡着。"), ("Boring. Babbu agrees.", "无聊。小奥托也这么觉得。")]),
 'Gan': ('ガンシン', [("My lady applauded. I need nothing more.", "大人鼓掌了。我别无所求。"), ("Performed to specification.", "已按要求完成演出。"), ("Acceptable. I will rehearse further.", "尚可。我会继续排练。"), ("I failed in front of her. Again.", "我又在她面前失败了。")],
         [("Remarkable. I recorded every line.", "了不起。我记下了每一句台词。"), ("A pleasant performance.", "令人愉快的演出。"), ("The timing was off throughout.", "节奏从头到尾都不对。")]),
}
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
C = zstandard.ZstdCompressor(level=19)
for lang, li in (('USen', 0), ('CNzh', 1)):
    for fn, tag, idx, n in (('Stage_Act', 'StageAct', 1, 4), ('Stage_Watch', 'StageWatch', 2, 3)):
        M, _ = msbtx.load(f'/home/claude/msg_in/usen/{lang}/{fn}.msbt.zst'); n0 = len(M.labels)
        for code, v in T.items():
            for k in range(n):
                lab = f'MID_SV_{tag}_{code}_m{k+1:02d}_01'; M.add(lab, (v[idx][k][li] + '\x00').encode(), f'MID_SV_{tag}_Asw_m{k+1:02d}_01'); i = M.labels[lab]
                fset(M, i, 3, v[0])
                fset(M, i, 7, '施設_キャラモーション再生(同意, EmoRelief)' if k == n - 1 else '施設_キャラモーション再生(喜び同意, EmoRelax)')
        open(G + f'{lang}/{fn}.msbt.zst', 'wb').write(C.compress(M.encode()))
        print(lang, fn, n0, '->', len(M.labels))
