"""Shenlo / Churness / Chiara: every facility and world-map line family a regular recruit has - bath, theatre (act /
watch), arena training, temple service, world-map exploring / camp / failed capture, task-strength lines, fast-travel
help. Engine of build_pair_facility.py (entries cloned from Troy's, speaker swapped, a voice reference by mood).
Churness and Chiara have one voiced line each in the game (their defeat line), used only on the 'bad outcome' lines."""
src = open('/home/claude/p1rec/build_pair_facility.py', encoding='utf8').read()
exec(src[:src.index('VOX = {')])
VOX = {'Hyo': dict(n=['MID_EV12_039_m01_014', 'MID_BD12_11_m02_001'], h=['MID_BD12_11_m01_001', 'MID_EV12_015_m01_020'], s=['MID_DIE_Hyo0_01', 'MID_BD12_11_m03_001']),
       'Day': dict(n=['MID_EV13_001_m01_020', 'MID_EV13_002_m01_022'], h=['MID_SC13_13_m06_001', 'MID_SC13_01_m04_002'], s=['MID_RETREAT_Day0_01', 'MID_EV_DIE_SC13_13_Day_001']),
       'Orp': dict(n=[''], h=[''], s=[''])}
SPK = {'Hyo': 'ヒョウシ', 'Day': 'ダヤン', 'Orp': 'オルフェウス'}
def R(pat, md, s, c, h): return (pat, md, {'Hyo': s, 'Day': c, 'Orp': h})
T = {
 'Thermae': [
  R('MID_SV_Thermae_%s_m01_01', 'h', ("Ahh. Hot water and nobody chasing me.", "啊。有热水，还没人追我。"), ("At last. A bath fit for a prince.", "总算。配得上王子的浴池。"), ("Warm water. I had forgotten the feeling.", "温水。我都忘了这种感觉。")),
  R('MID_SV_Thermae_%s_m01_02', 'n', ("Keep your hands off my things.", "别碰我的东西。"), ("The palace baths were larger.", "王宫的浴池更大。"), ("The steam rises and is gone. Lovely.", "水汽升起，然后消散。真美。")),
  R('MID_SV_Thermae_%s_m01_03', 'n', ("You hear the best gossip in here.", "这里能听到最好的小道消息。"), ("Do not splash. I mean it.", "别溅水。我是认真的。"), ("I could stay here an age. I will not.", "我可以在这里待上很久。但我不会。")),
  R('MID_SV_Thermae_%s_m02_01', 'h', ("Heheheh. I feel like a new man.", "嘿嘿嘿。感觉像换了个人。"), ("Refreshing. I feel quite myself again.", "神清气爽。我又是我了。"), ("Thank you. I will remember this.", "谢谢。我会记住的。")),
  R('MID_SV_Thermae_%s_m03_01', 'n', ("Clean enough. Let's go.", "够干净了。走吧。"), ("That will do.", "这样就行了。"), ("That was pleasant.", "很舒服。"))],
 'Stage_Act': [
  R('MID_SV_StageAct_%s_m01_01', 'h', ("Hear that? They love me!", "听见没？他们爱死我了！"), ("Of course they cheer. I was flawless.", "他们当然会欢呼。我万无一失。"), ("They are smiling. Did I do that?", "他们在笑。是因为我吗？")),
  R('MID_SV_StageAct_%s_m02_01', 'h', ("Not bad. I'm a natural liar, after all.", "不赖。毕竟我天生会骗人。"), ("A fine performance. As planned.", "出色的表演。一如计划。"), ("That went well, I think.", "我想，演得不错。")),
  R('MID_SV_StageAct_%s_m03_01', 'n', ("Eh. They clapped. Good enough.", "嗯。有人鼓掌。够了。"), ("Adequate. The script was beneath me.", "尚可。剧本配不上我。"), ("It was fine. I will practice.", "还可以。我会练习的。")),
  R('MID_SV_StageAct_%s_m04_01', 's', ("Why is it always like this?", "为什么老是这样？"), ("What a disgrace.", "真是耻辱。"), ("I am sorry. I lost my place.", "对不起。我忘了演到哪里。"))],
 'Stage_Watch': [
  R('MID_SV_StageWatch_%s_m01_01', 'h', ("Hah! Now that was a show!", "哈！这才叫演出！"), ("Marvelous. Worthy of a royal box.", "精彩。配得上王室包厢。"), ("Beautiful. I will remember every line.", "真美。每一句台词我都会记住。")),
  R('MID_SV_StageWatch_%s_m02_01', 'n', ("It was all right. Decent snacks.", "还行。零食不错。"), ("It held my interest.", "还算吸引我。"), ("A pleasant evening.", "愉快的夜晚。")),
  R('MID_SV_StageWatch_%s_m03_01', 's', ("I want my coin back.", "把钱还我。"), ("I have seen better at court.", "我在宫里看过更好的。"), ("They tried. That matters.", "他们尽力了。这很重要。"))],
 'Arena_Train': [
  R('MID_SV_ArenaTrain_%s_m01_01', 'n', ("You wanna go toe-to-toe with me?", "你想跟我单挑？"), ("Very well. Entertain me.", "好吧。让我尽兴。"), ("Shall we? Gently, at first.", "开始吧？先轻一点。")),
  R('MID_SV_ArenaTrain_%s_m02_01', 'n', ("No rules, right? Right.", "没有规矩，对吧？对。"), ("Do try to keep up.", "尽量跟上吧。"), ("Show me what you have learned.", "让我看看你学到了什么。")),
  R('MID_SV_ArenaTrain_%s_m03_01', 'h', ("Heheheh. Gotcha!", "嘿嘿嘿。逮到你了！"), ("Behold!", "看好了！"), ("Here.", "这里。")),
  R('MID_SV_ArenaTrain_%s_m04_01', 'h', ("Too slow!", "太慢了！"), ("Exactly as planned.", "完全按计划进行。"), ("Well struck.", "打得好。")),
  R('MID_SV_ArenaTrain_%s_m05_01', 'h', ("Told you I'd still win!", "我说过我照样会赢！"), ("I am stronger than you!", "我比你强！"), ("Thank you. That was good.", "谢谢。打得很好。")),
  R('MID_SV_ArenaTrain_%s_m06_01', 's', ("You bastard...", "你这混蛋……"), ("My plan was flawless!", "我的计划明明万无一失！"), ("You have grown. I am glad.", "你成长了。我很高兴。"))],
 'Serve': [
  R('MID_SV_Serve_%s_m01_01', 'n', ("Temple work? Me? Fine, fine.", "神殿的活儿？我？行吧行吧。"), ("A prince, scrubbing floors. Very well.", "王子擦地板。也罢。"), ("A quiet place. I know those well.", "安静的地方。我很熟悉。")),
  R('MID_SV_Serve_%s_m01_02', 'h', ("Easier than the Order's chores.", "比修道会的杂活轻松。"), ("I find I do not mind this.", "我发现我并不讨厌。"), ("It is good to be useful.", "能派上用场真好。")),
  R('MID_SV_Serve_%s_m01_03', 'n', ("Nice offering bowl. Solid silver?", "这供碗不错。纯银的？"), ("Do the gods accept late prayers?", "神明接受迟来的祈祷吗？"), ("I have outlasted some gods. Not these.", "我比某些神活得久。这几位不算。")),
  R('MID_SV_Serve_%s_m01_04', 'h', ("Done. And I stole nothing.", "干完了。我什么都没偷。"), ("Done. Flawlessly.", "完成了。无可挑剔。"), ("There. Just so.", "好了。恰到好处。")),
  R('MID_SV_Serve_%s_m01_05', 's', ("My back. Why me?", "我的腰。为什么是我？"), ("My hands were not made for this.", "我的手不是干这个的。"), ("I drifted. Forgive me.", "我走神了。见谅。")),
  R('MID_SV_Serve_%s_m01_06', 'n', ("Careful. They count the candles.", "小心。蜡烛他们是点过数的。"), ("Careful. That is older than my house.", "小心。那东西比我的家族还老。"), ("Slowly. There is time.", "慢慢来。时间还有。")),
  R('MID_SV_Serve_%s_m02_01', 'h', ("Heheheh. Spotless. Pay up.", "嘿嘿嘿。一尘不染。给钱。"), ("Perfect. As one would expect of me.", "完美。不愧是我。"), ("Perfect. I will remember today.", "完美。今天我会记住的。")),
  R('MID_SV_Serve_%s_m03_01', 'n', ("That's that. I'm off.", "就这样。我走了。"), ("It is finished.", "完成了。"), ("It is done.", "做完了。")),
  R('MID_SV_Serve_%s_m04_01', 'h', ("Not bad for a turncoat, right?", "对叛徒来说不赖吧？"), ("You did well. For a commoner.", "你做得不错。以平民来说。"), ("You worked well. Thank you.", "你做得很好。谢谢。")),
  R('MID_SV_Serve_%s_m05_01', 's', ("I broke it. Don't tell.", "我弄坏了。别说出去。"), ("What a disgrace.", "真是耻辱。"), ("I failed. I will try again.", "我失败了。我会再试一次。"))],
 'Gmap_Explore': [
  R('MID_Gmap_Explore_BAD_%s_001', 's', ("Nothing. Why is it always like this?", "什么都没有。为什么老是这样？"), ("Nothing. What a waste of my time.", "一无所获。白费我的时间。"), ("Nothing today. That is all right.", "今天没有收获。没关系。")),
  R('MID_Gmap_Explore_GOOD_%s_001', 'n', ("Found something. Finders keepers?", "找到东西了。谁捡到归谁？"), ("A find. Naturally.", "有所发现。理所当然。"), ("I found something. Look.", "我找到了东西。你看。")),
  R('MID_Gmap_Explore_PERFECT_%s_001', 'h', ("Heheheh! Look at this haul!", "嘿嘿嘿！看看这收获！"), ("Exquisite! Exactly as I planned.", "太好了！完全在我计划之中。"), ("Oh. This is very old. And very fine.", "啊。这东西很古老。也很精美。"))],
 'Gmap_Wait': [
  R('MID_Gmap_Fix_Normal_%s_m01_001', 'n', ("Camping. Great. My favorite.", "露营。真好。我最喜欢了。"), ("A tent. How rustic.", "帐篷。真有乡野风味。"), ("A fire and a sky. Good.", "有火，有天空。很好。")),
  R('MID_Gmap_Fix_Normal_%s_m02_001', 'h', ("Pass that bottle over here.", "把那瓶酒递过来。"), ("This is almost pleasant.", "这几乎称得上愉快。"), ("Tell me a story. Any story.", "给我讲个故事吧。什么都行。")),
  R('MID_Gmap_Fix_Normal_%s_m03_001', 'n', ("I'll take first watch. I don't sleep much.", "头一班岗我来。我睡得不多。"), ("Wake me if anything happens.", "有事就叫醒我。"), ("I will keep the watch. Sleep.", "我来守夜。睡吧。")),
  R('MID_Gmap_Fix_Normal_%s_m04_001', 'n', ("Who's cooking? Not me.", "谁做饭？反正不是我。"), ("Is there nothing sweet?", "没有甜的吗？"), ("The stars have moved since I last looked.", "自我上次看过，星星挪了位置。")),
  R('MID_Gmap_Fix_Normal_%s_m05_001', 'n', ("Quiet out here. Too quiet.", "这儿真安静。太安静了。"), ("We move at dawn. I have a plan.", "天亮出发。我有计划。"), ("Morning will come. It always does.", "天会亮的。它总会亮。"))],
 'Gmap_CaptureAnimal': [
  R('MID_Gmap_CaptureAnimalFailed_%s_001', 's', ("It got away. Why me?", "跑掉了。为什么是我？"), ("It fled. The impudence.", "它逃了。真是无礼。"), ("It ran. Good for it.", "它跑了。也好。"))],
 'LikesDislikes': [
  R('MID_Strengths_%s_m01', 's', ("Me? You're kidding.", "我？你开玩笑吧。"), ("This is beneath me.", "这种事配不上我。"), ("I am not suited to this.", "这件事我不合适。")),
  R('MID_Strengths_%s_m02', 'n', ("Fine. I'll manage.", "行吧。我应付得来。"), ("I can manage it.", "我应付得来。"), ("I can do it.", "我可以做。")),
  R('MID_Strengths_%s_m03', 'h', ("Heh. Leave it to me.", "嘿。交给我。"), ("Leave it to me.", "交给我吧。"), ("Gladly.", "乐意效劳。")),
  R('MID_Strengths_%s_m04', 'h', ("Now that's my kind of job!", "这才是我干的活儿！"), ("My plan for this is flawless.", "这件事我有万全之策。"), ("I have waited for this.", "我一直在等这个。"))],
}
FT = {'MID_FT_CharacterHelp_Hyo': ("A former Mediator of the Order of Mithras.", "米特拉斯修道会的前调停者。"),
      'MID_FT_CharacterHelp_Day': ("The younger prince of Saramis.", "萨拉弥斯的年轻王子。"),
      'MID_FT_CharacterHelp_Orp': ("The keeper who waited in Solomon.", "在索罗门守候的看守者。")}
exec(src[src.index('n = 0\nfor lang, li in'):])
