"""Gilchris / Lechner: every facility and world-map line family a regular recruit has - bath, theatre (act / watch),
arena training, temple service, world-map exploring / camp / failed capture, task-strength lines, fast-travel help.
Engine of build_pair_facility.py (entries cloned from Troy's, speaker swapped, a short voice clip by mood)."""
src = open('/home/claude/p1rec/build_pair_facility.py', encoding='utf8').read()
exec(src[:src.index('VOX = {')])
VOX = {'Gil': dict(n=['MID_EV20_017_m01_025', 'MID_EV20_017_m01_019'], h=['MID_EV20_017_m01_019', 'MID_EV20_017_m01_025'], s=['MID_EV14_109_m01_004', 'MID_EV14_061_m01_023']),
       'Lec': dict(n=['MID_EV14_023_m01_022', 'MID_EV14_036_m01_015'], h=['MID_EV14_036_m01_045', 'MID_EV14_036_m01_042'], s=['MID_EV14_037_m01_006', 'MID_EV14_023_m01_033'])}
SPK = {'Gil': 'ギルキルス', 'Lec': 'レヒネル'}
def R(pat, md, g, l): return (pat, md, {'Gil': g, 'Lec': l})
T = {
 'Thermae': [
  R('MID_SV_Thermae_%s_m01_01', 'h', ("Ahh. A bath fit for a king.", "啊。配得上国王的浴池。"), ("Hah. Hot water and no chains.", "哈。有热水，没镣铐。")),
  R('MID_SV_Thermae_%s_m01_02', 'n', ("Guard the door. No, the other door too.", "守住门。不对，另一扇也守住。"), ("First bath in... never mind how long.", "上次洗澡是……算了，不提了。")),
  R('MID_SV_Thermae_%s_m01_03', 'n', ("No one can stab me in here. Surely.", "在这儿总没人能捅我了吧。"), ("Scars sting less in the steam.", "泡在蒸汽里，伤疤没那么疼。")),
  R('MID_SV_Thermae_%s_m02_01', 'h', ("Splendid! I feel like a new monarch.", "妙极了！感觉像是新登基一般。"), ("Hehe. Clean dog, same teeth.", "嘿嘿。狗洗干净了，牙还是那副牙。")),
  R('MID_SV_Thermae_%s_m03_01', 'n', ("Adequate. The palace baths were larger.", "尚可。宫里的浴池更大。"), ("Not bad. I'd pay for that. Almost.", "不赖。我愿意为这个掏钱。差一点。"))],
 'Stage_Act': [
  R('MID_SV_StageAct_%s_m01_01', 'h', ("Did you hear them? They adore their king!", "听到了吗？他们爱戴他们的国王！"), ("Hah! They cheered for the Mad Dog!", "哈！他们在为疯狗喝彩！")),
  R('MID_SV_StageAct_%s_m02_01', 'h', ("A fine performance. Naturally.", "精彩的演出。理所当然。"), ("Went alright. Nobody threw anything.", "还行。没人往台上扔东西。")),
  R('MID_SV_StageAct_%s_m03_01', 'n', ("It sufficed. The others held me back.", "勉强过关。是其他人拖了我后腿。"), ("Eh. I've pulled off better cons.", "嗯。我演过更像样的骗局。")),
  R('MID_SV_StageAct_%s_m04_01', 's', ("Nothing ever goes my way!", "从来没有一件事顺心！"), ("Tch. I'm a biter, not an actor.", "啧。我是咬人的，不是演戏的。"))],
 'Stage_Watch': [
  R('MID_SV_StageWatch_%s_m01_01', 'h', ("Magnificent! Bring the players to court!", "精彩绝伦！把演员带到宫里来！"), ("Hah! Now that was worth the coin.", "哈！这钱花得值。")),
  R('MID_SV_StageWatch_%s_m02_01', 'n', ("A pleasant enough diversion.", "还算愉快的消遣。"), ("Not bad. I stayed awake.", "不赖。我没睡着。")),
  R('MID_SV_StageWatch_%s_m03_01', 's', ("Dreadful. Someone should be flogged.", "糟透了。该有人挨鞭子。"), ("Bah. I want my money back.", "呸。把钱还我。"))],
 'Arena_Train': [
  R('MID_SV_ArenaTrain_%s_m01_01', 'n', ("You dare raise a hand to a king? ...Fine.", "你敢对国王动手？……行吧。"), ("Oho. You might actually bite back.", "哦嚯。你说不定真会咬回来。")),
  R('MID_SV_ArenaTrain_%s_m02_01', 'n', ("Show me what my army is made of.", "让我看看我的军队是什么成色。"), ("Let's see what you've got, boss.", "让我瞧瞧你的本事，老大。")),
  R('MID_SV_ArenaTrain_%s_m03_01', 'h', ("Here I come!", "我来了！"), ("Come out and play!", "出来玩玩吧！")),
  R('MID_SV_ArenaTrain_%s_m04_01', 'h', ("Hah! Kneel before Arago!", "哈！在亚拉格面前跪下！"), ("Hehe. Nothing like messing with prey.", "嘿嘿。戏弄猎物最有意思了。")),
  R('MID_SV_ArenaTrain_%s_m05_01', 'h', ("A worthy bout. You may be proud.", "不错的比试。你可以引以为傲。"), ("Good scrap. Again sometime.", "打得痛快。改天再来。")),
  R('MID_SV_ArenaTrain_%s_m06_01', 's', ("Damn it... So I lose yet again.", "可恶……我又输了。"), ("Tch. You got lucky.", "啧。算你走运。"))],
 'Serve': [
  R('MID_SV_Serve_%s_m01_01', 'n', ("A king, doing chores. Very well.", "国王居然干杂活。也罢。"), ("Work, huh. Fine. What's it pay?", "干活啊。行。给多少钱？")),
  R('MID_SV_Serve_%s_m01_02', 'h', ("I am rather good at giving directions.", "我相当擅长发号施令。"), ("Hah. Easier than hauling cargo.", "哈。比搬货轻松。")),
  R('MID_SV_Serve_%s_m01_03', 'n', ("The gods are watching. Stand in front of me.", "神明在看着。站到我前面来。"), ("Temples make my teeth itch.", "一进神殿我牙就痒。")),
  R('MID_SV_Serve_%s_m01_04', 'h', ("See? Even this, I do royally.", "看见没？这种事我也干得有王者风范。"), ("I'm good at this. Don't tell anyone.", "这个我拿手。别告诉别人。")),
  R('MID_SV_Serve_%s_m01_05', 's', ("My back... Where are the servants?", "我的腰……仆人们呢？"), ("Are we done? I'm starving.", "完了没？我饿死了。")),
  R('MID_SV_Serve_%s_m01_06', 'n', ("Carefully! That is worth more than you.", "小心点！那东西比你值钱。"), ("Careful. Break it and they dock my pay.", "小心。打碎了要扣我工钱。")),
  R('MID_SV_Serve_%s_m02_01', 'h', ("Flawless. As one expects of a king.", "完美无瑕。不愧是国王。"), ("Done and done. Pay up.", "干完了。给钱。")),
  R('MID_SV_Serve_%s_m03_01', 'n', ("That will do. I take my leave.", "这样就行了。朕告退了。"), ("That's that. I'm off.", "就这样。我走了。")),
  R('MID_SV_Serve_%s_m04_01', 'h', ("Not bad for a crowned head, eh?", "对戴王冠的人来说不赖吧？"), ("Not bad for a mad dog, eh?", "对一条疯狗来说不赖吧？")),
  R('MID_SV_Serve_%s_m05_01', 's', ("This is beneath me. Clearly.", "这种事显然有失我的身份。"), ("Bah. I bite things. I don't polish them.", "呸。我是咬东西的，不是擦东西的。"))],
 'Gmap_Explore': [
  R('MID_Gmap_Explore_BAD_%s_001', 's', ("Nothing. What a waste of a king's time.", "一无所获。白白浪费国王的时间。"), ("Nothing. Somebody got here first.", "什么都没有。有人抢先了。")),
  R('MID_Gmap_Explore_GOOD_%s_001', 'n', ("A fair tribute from the land.", "这片土地献上的贡品还算像样。"), ("Found something. Finders keepers.", "找到东西了。谁找到归谁。")),
  R('MID_Gmap_Explore_PERFECT_%s_001', 'h', ("Treasure! It is mine by royal right!", "宝物！按王权这归我所有！"), ("Jackpot! Hehe... Hehehe!", "发了！嘿嘿……嘿嘿嘿！"))],
 'Gmap_Wait': [
  R('MID_Gmap_Fix_Normal_%s_m01_001', 'n', ("A tent? Where is the royal pavilion?", "帐篷？王家的大帐在哪儿？"), ("Camping. Slept in worse. Slept in a grave.", "露营。睡过更差的地方。还睡过坟墓。")),
  R('MID_Gmap_Fix_Normal_%s_m02_001', 'h', ("The fire is warm. Sit where I can see you.", "篝火很暖。坐到我看得见的地方。"), ("Fire, meat, nobody chasing me. Good night.", "有火，有肉，没人追我。好夜晚。")),
  R('MID_Gmap_Fix_Normal_%s_m03_001', 'n', ("Post double sentries. Triple, if you can.", "哨兵加一倍。可以的话加两倍。"), ("I'll take the watch. I smell trouble first.", "我来守夜。有麻烦我最先闻到。")),
  R('MID_Gmap_Fix_Normal_%s_m04_001', 'n', ("I wonder if Aswan is looking at these stars.", "不知亚丝望是否也在看这片星空。"), ("Open road tomorrow. Legs are itching.", "明天路就通了。腿痒了。")),
  R('MID_Gmap_Fix_Normal_%s_m05_001', 'n', ("Hm? I was not dozing. Kings do not doze.", "嗯？我没打瞌睡。国王不打瞌睡。"), ("Hm? Just counting coin. Go away.", "嗯？数钱呢。走开。"))],
 'Gmap_CaptureAnimal': [
  R('MID_Gmap_CaptureAnimalFailed_%s_001', 's', ("It fled! Guards, after it!", "它跑了！卫兵，快追！"), ("It got away? From ME?", "它跑了？从我手里？"))],
 'LikesDislikes': [
  R('MID_Strengths_%s_m01', 's', ("You ask this of a king?", "你让国王干这个？"), ("Not my kind of job, boss.", "这不是我的活儿，老大。")),
  R('MID_Strengths_%s_m02', 'n', ("Very well. I shall manage.", "也罢。朕应付得来。"), ("Eh. I'll manage.", "嗯。能应付。")),
  R('MID_Strengths_%s_m03', 'h', ("Leave it to your king.", "交给你的国王吧。"), ("Easy money.", "轻松钱。")),
  R('MID_Strengths_%s_m04', 'h', ("I was born for this!", "我生来就是干这个的！"), ("Hah! Let me off the leash!", "哈！松开链子吧！"))],
}
FT = {'MID_FT_CharacterHelp_Gil': ("The king of Arago, far from his throne.", "远离王座的亚拉格之王。")}
exec(src[src.index('n = 0\nfor lang, li in'):])
